import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
import yaml

from app.db import get_connection
from app.cognitive.watson_client import analyze_text
from app.rpa.worker import run_rpa_task

PROCESSES_DIR = Path("app/processes")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def list_processes():
    processes = []
    if not PROCESSES_DIR.exists():
        return processes
    for p in sorted(PROCESSES_DIR.glob("*.yaml")):
        with p.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        data["_file"] = p.name
        processes.append(data)
    return processes


def _find_process_for_intent(intent: str):
    for proc in list_processes():
        if proc.get("intent") == intent or proc.get("process_id") == intent:
            return proc
    return None


def _log_audit(conn, ticket_id: str, actor: str, action: str, details: str):
    conn.execute(
        "INSERT INTO audit_logs (ticket_id, actor, action, details, created_at) VALUES (?, ?, ?, ?, ?)",
        (ticket_id, actor, action, details, _now_iso()),
    )


def process_user_request(employee_id: str, text: str):
    ticket_id = f"CPA-{uuid.uuid4().hex[:6].upper()}"
    nlu = analyze_text(text)
    intent = nlu.get("intent", "GENERAL_IT_TRIAGE")
    confidence = float(nlu.get("confidence", 0.0))
    sentiment = nlu.get("sentiment", "neutral")
    entities = json.dumps(nlu.get("entities", {}))

    proc = _find_process_for_intent(intent)
    threshold = float(proc.get("confidence_threshold", 0.85)) if proc else 0.85
    auto_eligible = bool(proc and confidence >= threshold and proc.get("auto_resolve", True))

    rpa_result = {"status": "skipped", "screenshot": None, "message": "Escalated to L2 Agent Assist"}
    status = "Escalated_L2"

    if auto_eligible:
        rpa_result = run_rpa_task(ticket_id=ticket_id, intent=intent, payload={"employee_id": employee_id, "text": text})
        status = "Auto_Resolved" if rpa_result.get("status") == "success" else "RPA_Failed"

    screenshot_path = rpa_result.get("screenshot")
    now = _now_iso()

    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO tickets (
                ticket_id, employee_id, request_text, intent, confidence,
                sentiment, entities, status, screenshot_path, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (ticket_id, employee_id, text, intent, confidence, sentiment, entities, status, screenshot_path, now, now),
        )
        _log_audit(conn, ticket_id, "WatsonNLU", "NLU_ANALYZED", f"intent={intent}, confidence={confidence:.2f}, sentiment={sentiment}")
        if auto_eligible:
            _log_audit(conn, ticket_id, "PlaywrightRPA", "RPA_EXECUTED", rpa_result.get("message", "Executed"))
        else:
            _log_audit(conn, ticket_id, "Orchestrator", "ESCALATED_L2", f"Confidence {confidence:.2f} below threshold {threshold:.2f} or manual review required")
        conn.commit()
    finally:
        conn.close()

    return {
        "ticket_id": ticket_id,
        "employee_id": employee_id,
        "intent": intent,
        "confidence": confidence,
        "sentiment": sentiment,
        "status": status,
        "screenshot_path": screenshot_path,
        "rpa_message": rpa_result.get("message"),
    }


def approve_ticket(ticket_id: str, reviewer: str = "L2_Agent", notes: str = ""):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
        if not row:
            raise ValueError(f"Ticket {ticket_id} not found")
        rpa_result = run_rpa_task(
            ticket_id=ticket_id,
            intent=row["intent"],
            payload={"employee_id": row["employee_id"], "text": row["request_text"]},
        )
        new_status = "Approved_Resolved" if rpa_result.get("status") == "success" else "RPA_Failed"
        screenshot = rpa_result.get("screenshot") or row["screenshot_path"]
        conn.execute(
            "UPDATE tickets SET status = ?, screenshot_path = ?, updated_at = ? WHERE ticket_id = ?",
            (new_status, screenshot, _now_iso(), ticket_id),
        )
        _log_audit(conn, ticket_id, reviewer, "L2_APPROVED", f"notes={notes}; rpa={rpa_result.get('message')}")
        conn.commit()
        return {"ticket_id": ticket_id, "status": new_status, "screenshot_path": screenshot}
    finally:
        conn.close()


def reject_ticket(ticket_id: str, reviewer: str = "L2_Agent", notes: str = ""):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
        if not row:
            raise ValueError(f"Ticket {ticket_id} not found")
        conn.execute(
            "UPDATE tickets SET status = ?, updated_at = ? WHERE ticket_id = ?",
            ("Rejected", _now_iso(), ticket_id),
        )
        _log_audit(conn, ticket_id, reviewer, "L2_REJECTED", f"notes={notes}")
        conn.commit()
        return {"ticket_id": ticket_id, "status": "Rejected"}
    finally:
        conn.close()


def retry_ticket_rpa(ticket_id: str):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
        if not row:
            raise ValueError(f"Ticket {ticket_id} not found")
        rpa_result = run_rpa_task(
            ticket_id=ticket_id,
            intent=row["intent"],
            payload={"employee_id": row["employee_id"], "text": row["request_text"]},
        )
        new_status = "Auto_Resolved" if rpa_result.get("status") == "success" else "RPA_Failed"
        screenshot = rpa_result.get("screenshot") or row["screenshot_path"]
        conn.execute(
            "UPDATE tickets SET status = ?, screenshot_path = ?, updated_at = ? WHERE ticket_id = ?",
            (new_status, screenshot, _now_iso(), ticket_id),
        )
        _log_audit(conn, ticket_id, "PlaywrightRPA", "RPA_RETRIED", rpa_result.get("message", "Retried"))
        conn.commit()
        return {"ticket_id": ticket_id, "status": new_status, "screenshot_path": screenshot}
    finally:
        conn.close()


def get_metrics_summary():
    conn = get_connection()
    try:
        total = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        auto_resolved = conn.execute("SELECT COUNT(*) FROM tickets WHERE status IN ('Auto_Resolved', 'Approved_Resolved')").fetchone()[0]
        escalated = conn.execute("SELECT COUNT(*) FROM tickets WHERE status = 'Escalated_L2'").fetchone()[0]
        avg_conf = conn.execute("SELECT COALESCE(AVG(confidence), 0) FROM tickets").fetchone()[0]
        return {
            "total_tickets": total,
            "resolved_tickets": auto_resolved,
            "escalated_tickets": escalated,
            "avg_confidence": round(float(avg_conf), 4),
            "automation_rate": round((auto_resolved / total) * 100, 1) if total else 0.0,
        }
    finally:
        conn.close()

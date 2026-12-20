from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.db import init_db, get_connection
from app.orchestrator.engine import (
    list_processes,
    process_user_request,
    approve_ticket,
    reject_ticket,
    retry_ticket_rpa,
    get_metrics_summary,
)

app = FastAPI(title="AutoDesk AI — Cognitive Process Automation API", version="2.5.0")


@app.on_event("startup")
def on_startup():
    init_db()


class TicketRequest(BaseModel):
    employee_id: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)


class DecisionRequest(BaseModel):
    reviewer: str = Field(default="L2_Agent")
    notes: str = Field(default="")


@app.get("/health")
def health():
    return {"status": "online", "service": "autodesk-ai-cpa", "version": "2.5.0"}


@app.get("/processes")
def get_processes():
    return {"processes": list_processes()}


@app.post("/tickets")
def create_ticket(payload: TicketRequest):
    try:
        return process_user_request(employee_id=payload.employee_id, text=payload.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": "ticket_processing_failed", "message": str(exc)})


@app.get("/tickets")
def list_tickets(
    status: Optional[str] = Query(default=None),
    intent: Optional[str] = Query(default=None),
    employee_id: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
):
    conn = get_connection()
    try:
        clauses = []
        params = []
        if status:
            clauses.append("status = ?")
            params.append(status)
        if intent:
            clauses.append("intent = ?")
            params.append(intent)
        if employee_id:
            clauses.append("employee_id = ?")
            params.append(employee_id)
        if q:
            clauses.append("(ticket_id LIKE ? OR request_text LIKE ? OR intent LIKE ?)")
            like = f"%{q}%"
            params.extend([like, like, like])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM tickets {where_sql} ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        rows = conn.execute(sql, tuple(params)).fetchall()
        return {"tickets": [dict(r) for r in rows]}
    finally:
        conn.close()


@app.get("/tickets/{ticket_id}")
def get_ticket_detail(ticket_id: str):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail={"error": "ticket_not_found", "ticket_id": ticket_id})
        audits = conn.execute(
            "SELECT * FROM audit_logs WHERE ticket_id = ? ORDER BY id ASC",
            (ticket_id,),
        ).fetchall()
        return {"ticket": dict(row), "audit_timeline": [dict(a) for a in audits]}
    finally:
        conn.close()


@app.post("/tickets/{ticket_id}/approve")
def approve_ticket_endpoint(ticket_id: str, payload: DecisionRequest):
    try:
        return approve_ticket(ticket_id=ticket_id, reviewer=payload.reviewer, notes=payload.notes)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail={"error": "ticket_not_found", "message": str(exc)})
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": "approval_failed", "message": str(exc)})


@app.post("/tickets/{ticket_id}/reject")
def reject_ticket_endpoint(ticket_id: str, payload: DecisionRequest):
    try:
        return reject_ticket(ticket_id=ticket_id, reviewer=payload.reviewer, notes=payload.notes)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail={"error": "ticket_not_found", "message": str(exc)})
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": "rejection_failed", "message": str(exc)})


@app.post("/tickets/{ticket_id}/retry")
def retry_ticket_endpoint(ticket_id: str):
    try:
        return retry_ticket_rpa(ticket_id=ticket_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail={"error": "ticket_not_found", "message": str(exc)})
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": "rpa_retry_failed", "message": str(exc)})


@app.get("/metrics")
def metrics():
    return get_metrics_summary()


@app.get("/screenshots/{filename}")
def get_screenshot(filename: str):
    safe_name = Path(filename).name
    path = Path("data") / safe_name
    if not path.exists():
        raise HTTPException(status_code=404, detail={"error": "screenshot_not_found", "filename": safe_name})
    return FileResponse(path)

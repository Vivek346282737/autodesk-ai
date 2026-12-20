from app.rpa.worker import run_account_unlock_rpa

def run_rpa_task(ticket_id: str, intent: str, payload: dict) -> dict:
    emp_id = payload.get("employee_id", "EMP101")
    text = payload.get("text", "").upper()
    system_name = "SAP"
    for sys_name in ["VPN", "JIRA", "OUTLOOK", "GITHUB", "AWS", "ERP"]:
        if sys_name in text:
            system_name = sys_name
            break
    res = run_account_unlock_rpa(emp_id=emp_id, system_name=system_name)
    return {
        "status": "success" if res.get("success") else "failed",
        "screenshot": res.get("evidence_screenshot"),
        "message": f"{intent} ({ticket_id}): {res.get('portal_result', 'OK')}",
    }

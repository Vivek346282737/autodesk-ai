from fastapi.testclient import TestClient
from app.main import app
from app.db import init_db

init_db()
client = TestClient(app)


def test_e2e_lifecycle():
    # 1. Health check
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "online"

    # 2. Create ticket
    r = client.post("/tickets", json={"employee_id": "EMP101", "text": "Mera SAP account lock ho gaya hai, unlock kar do"})
    assert r.status_code == 200
    created = r.json()
    tid = created["ticket_id"]
    assert tid.startswith("CPA-")

    # 3. Filter & search tickets
    r = client.get("/tickets", params={"employee_id": "EMP101", "q": "SAP"})
    assert r.status_code == 200
    assert any(t["ticket_id"] == tid for t in r.json()["tickets"])

    # 4. Ticket detail & audit timeline
    r = client.get(f"/tickets/{tid}")
    assert r.status_code == 200
    detail = r.json()
    assert detail["ticket"]["ticket_id"] == tid
    assert len(detail["audit_timeline"]) >= 1

    # 5. Approve & Retry RPA
    r = client.post(f"/tickets/{tid}/approve", json={"reviewer": "L2_Tester", "notes": "Verified"})
    assert r.status_code == 200
    r = client.post(f"/tickets/{tid}/retry")
    assert r.status_code == 200

    # 6. Reject another ticket
    r2 = client.post("/tickets", json={"employee_id": "EMP204", "text": "Need VPN access"})
    tid2 = r2.json()["ticket_id"]
    r_rej = client.post(f"/tickets/{tid2}/reject", json={"reviewer": "L2_Tester", "notes": "Missing manager approval"})
    assert r_rej.status_code == 200
    assert r_rej.json()["status"] == "Rejected"

    # 7. Metrics
    m = client.get("/metrics")
    assert m.status_code == 200
    assert m.json()["total_tickets"] >= 2


if __name__ == "__main__":
    test_e2e_lifecycle()
    print("E2E tests passed!")

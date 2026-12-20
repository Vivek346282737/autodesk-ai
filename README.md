# AutoDesk AI — Cognitive Process Automation (CPA) Suite

[![CI](https://github.com/Vivek346282737/autodesk-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/Vivek346282737/autodesk-ai/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-FF4B4B?logo=streamlit&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-RPA-2EAD33?logo=playwright&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Audit_Logs-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue)

An enterprise-grade **Cognitive Process Automation (CPA)** platform that transforms declarative YAML process definitions into automated, auditable IT, IAM, and Finance workflows. Built with **IBM Watson NLU** for intent and sentiment triage, an **OpenAPI-style skill orchestrator**, **Playwright headless RPA** with screenshot evidence, and dual **User Assist** and **Agent Assist** interfaces.

---

## Live Preview

![AutoDesk AI Dashboard](docs/assets/dashboard.png)

---

## Architecture

```mermaid
flowchart TD
    A[Unstructured Request<br/>English / Hinglish] --> B[IBM Watson NLU<br/>+ Local Fallback]
    B --> C[YAML Orchestrator<br/>Confidence & SLA Rules]
    C -->|High Confidence| D[Playwright RPA Worker<br/>+ Screenshot Evidence]
    C -->|Low Confidence / High Risk| E[Agent Assist<br/>L2 Human-in-the-Loop]
    D --> F[(SQLite DB &<br/>Immutable Audit Logs)]
    E --> F
```

---

## Key Capabilities

- **Cognitive Triage (`app/cognitive/watson_client.py`)** — Integrates the `ibm-watson` NLU SDK for intent, entity, and sentiment analysis with a local fallback adapter so the suite runs out of the box without cloud credentials.
- **Declarative Process Engine (`app/processes/*.yaml`)** — Defines SOP rules, confidence thresholds, SLAs, and routing policies in YAML (`account_unlock.yaml`, `access_request.yaml`, `invoice_dispute.yaml`).
- **Orchestrator & Skill Registry (`app/orchestrator/engine.py`, `docs/openapi_skills.yaml`)** — Gates auto-resolution vs. L2 escalation, supports filtering/search, and exposes RPA retry endpoints.
- **Headless RPA Execution (`app/rpa/worker.py`)** — Automates legacy portal actions via Playwright Chromium and serves screenshot evidence at `/screenshots/{filename}`.
- **Dual Assistance UI (`app/ui/dashboard.py`)**
  - **User Assist:** Self-service intake with 1-click sample prompts and live backend health status.
  - **Agent Assist:** L2 copilot queue with status filtering, keyword search, audit timeline, approve/reject/retry controls, and RPA evidence gallery.
- **Observability & Governance** — Real-time metrics dashboard, intent/sentiment breakdown charts, CSV exports, SQLite immutable audit trail, and end-to-end automated tests.

---

## API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health check |
| `GET` | `/processes` | List loaded YAML process definitions |
| `POST` | `/tickets` | Submit a request for NLU triage and orchestration |
| `GET` | `/tickets` | Filter/search tickets (`status`, `intent`, `employee_id`, `q`) |
| `GET` | `/tickets/{ticket_id}` | Ticket detail + immutable audit timeline |
| `POST` | `/tickets/{ticket_id}/approve` | L2 approve and execute RPA skill |
| `POST` | `/tickets/{ticket_id}/reject` | L2 reject with reviewer notes |
| `POST` | `/tickets/{ticket_id}/retry` | Re-run failed Playwright RPA task |
| `GET` | `/metrics` | Automation rate, volume, and average confidence |
| `GET` | `/screenshots/{filename}` | Serve Playwright RPA screenshot evidence |

---

## Quick Start

```powershell
git clone https://github.com/Vivek346282737/autodesk-ai.git
cd autodesk-ai
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

**Start Backend:** `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`  
**Start UI:** `python -m streamlit run app/ui/dashboard.py --server.port 8501`  
**Run E2E Tests:** `$env:PYTHONPATH="."; python tests\test_e2e.py`

---

## Delivery Documentation

- **Process Definition Document:** [`docs/PDD.md`](docs/PDD.md)
- **Solution Design Document:** [`docs/SDD.md`](docs/SDD.md)
- **Skill Registry Spec:** [`docs/openapi_skills.yaml`](docs/openapi_skills.yaml)

---

## License

MIT — see [`LICENSE`](LICENSE) for details.

# AutoDesk AI — Cognitive Process Automation Suite

A modular enterprise service desk platform that converts declarative **process definitions** into automated IT, IAM, and Finance workflows. It combines **IBM Watson NLU** for intent and sentiment analysis, an **OpenAPI-style skill orchestrator**, **Playwright RPA** for legacy portal execution, and dual **User Assist** and **Agent Assist** interfaces.

## Key Capabilities

- **Cognitive Triage (pp/cognitive/watson_client.py)**: Uses the ibm-watson NLU SDK with a local fallback adapter so the suite runs out of the box without cloud credentials.
- **Process Definition Engine (pp/processes/*.yaml)**: Declarative YAML SOPs defining confidence thresholds, SLAs, and routing rules.
- **Orchestrator & Skill Registry (pp/orchestrator/engine.py)**: Chains backend actions, gates auto-resolution vs. escalation, and supports RPA retries.
- **RPA Execution (pp/rpa/worker.py)**: Headless Playwright Chromium worker with screenshot evidence served via /screenshots/{filename}.
- **Dual Assistance UI (pp/ui/dashboard.py)**:
  - **User Assist**: Self-service intake with 1-click demo prompts.
  - **Agent Assist**: L2 copilot queue with search/status filtering, audit timeline, approve/reject/retry controls, and RPA evidence gallery.
- **Observability & Delivery Docs**: Metrics dashboard, intent/sentiment charts, CSV exports, SQLite audit logs, E2E test suite (	ests/test_e2e.py), plus docs/PDD.md and docs/SDD.md.

## Quick Start

1. Start FastAPI backend:
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
2. Start Streamlit UI (in a second terminal):
   python -m streamlit run app/ui/dashboard.py --server.port 8501
3. Run E2E verification:
   $env:PYTHONPATH="."; python tests\test_e2e.py

## License
MIT

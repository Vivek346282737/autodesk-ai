# Solution Design Document (SDD) — AutoDesk AI v2.5

## Architecture Layers
- **Cognitive Layer (`app/cognitive/watson_client.py`)**: `ibm-watson` NLU adapter for intent, entity, and sentiment extraction with local fallback.
- **Process Definition Layer (`app/processes/*.yaml`)**: Declarative YAML SOP rules, SLAs, and confidence thresholds.
- **Orchestration Layer (`app/orchestrator/engine.py`)**: Routes requests to automated RPA skills or L2 human-in-the-loop escalation.
- **RPA Worker (`app/rpa/worker.py`)**: Headless Playwright Chromium automation storing screenshot evidence under `data/`.
- **Persistence & Audit (`app/db.py`)**: SQLite database storing `tickets` and immutable `audit_logs`.
- **Dual UI (`app/ui/dashboard.py`)**:
  - **User Assist**: Self-service intake with 1-click sample prompts.
  - **Agent Assist**: L2 queue with filtering, search, audit timeline, approve/reject/retry controls, and evidence viewer.
- **API & Testing (`app/main.py`, `tests/test_e2e.py`)**: FastAPI REST service documented via `docs/openapi_skills.yaml` and verified with automated E2E tests.

# AutoDesk AI — Cognitive Process Automation (CPA) Suite

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-FF4B4B?logo=streamlit&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-RPA-2EAD33?logo=playwright&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Audit_Logs-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue)

An enterprise-grade **Cognitive Process Automation (CPA)** platform that transforms declarative YAML process definitions into automated, auditable IT, IAM, and Finance workflows. Built with **IBM Watson NLU** for intent and sentiment triage, an **OpenAPI-style skill orchestrator**, **Playwright headless RPA** with screenshot evidence, and dual **User Assist** and **Agent Assist** interfaces.

---

## Architecture

```text
Unstructured Request (English / Hinglish)
                │
                ▼
     ┌─────────────────────┐
     │   IBM Watson NLU    │  (Intent, Entity & Sentiment Extraction)
     │   + Local Fallback  │
     └──────────┬──────────┘
                │
                ▼
     ┌─────────────────────┐
     │  YAML Orchestrator  │  (Confidence Thresholds & Routing Rules)
     │  app/processes/*.yaml│
     └────┬───────────┬────┘
          │           │
   High Confidence  Low Confidence / High Risk
          │           │
          ▼           ▼
   ┌─────────────┐  ┌──────────────────┐
   │ Playwright  │  │  Agent Assist    │
   │ RPA Worker  │  │  (L2 Human Loop) │
   └──────┬──────┘  └────────┬─────────┘
          │                  │
          └────────┬─────────┘
                   ▼
        ┌─────────────────────┐
        │ SQLite + Audit Logs │  (Immutable Timeline & Evidence)
        └─────────────────────┘

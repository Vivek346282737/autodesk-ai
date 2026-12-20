# Process Definition Document (PDD) — AutoDesk AI

## Objective
Convert unstructured employee IT, IAM, and Finance service requests into structured, auditable workflows with confidence-gated automation.

## In-Scope Processes
1. **SAP Account Unlock (`account_unlock.yaml`)**: High-confidence requests auto-resolved via Playwright headless RPA with screenshot evidence.
2. **Access Request (`access_request.yaml`)**: IAM/VPN provisioning requests routed based on confidence threshold and approval policy.
3. **Invoice Dispute (`invoice_dispute.yaml`)**: High-risk Finance requests escalated to L2 Agent Assist for human-in-the-loop review.

## Exception & Governance Handling
- Requests below confidence threshold or flagged as negative sentiment escalate to **Agent Assist**.
- Every NLU analysis, RPA execution, approval, rejection, and retry is recorded in SQLite `audit_logs`.

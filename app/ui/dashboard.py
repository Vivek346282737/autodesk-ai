import os
from pathlib import Path
import pandas as pd
import requests
import streamlit as st
import yaml

API_URL = os.getenv("AUTODESK_API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="AutoDesk AI v2.5 — Cognitive Process Automation",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
.hero-box {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    padding: 20px 24px;
    border-radius: 12px;
    border: 1px solid #334155;
    margin-bottom: 16px;
}
.hero-title { color: #ffffff; font-size: 24px; font-weight: 700; margin: 0 0 8px 0; }
.badge {
    display: inline-block; background: #2563eb; color: #ffffff;
    padding: 4px 12px; border-radius: 999px; font-size: 12px; font-weight: 600; margin-right: 6px;
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## ⚡ AutoDesk AI v2.5")
    st.caption("Cognitive Process Automation Suite")
    st.markdown("---")
    try:
        r = requests.get(f"{API_URL}/health", timeout=2)
        if r.ok:
            st.success("API Backend: Online")
        else:
            st.error("API Backend: Degraded")
    except Exception:
        st.error("API Backend: Offline")
    st.code(f"Endpoint: {API_URL}", language="text")
    st.markdown("---")
    st.markdown("### Active Capabilities")
    st.markdown("""
    - IBM Watson NLU Adapter
    - YAML Process Definition Engine
    - Playwright Headless RPA Worker
    - SQLite Persistence & Audit Logs
    - Dual User / Agent Assist Views
    """)

st.markdown("""
<div class="hero-box">
    <div class="hero-title">AutoDesk AI — Cognitive Process Automation Suite</div>
    <span class="badge">Watson NLU</span>
    <span class="badge">YAML Orchestrator</span>
    <span class="badge">Playwright RPA</span>
    <span class="badge">User & Agent Assist</span>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "💬 User Assist (Self-Service)",
    "🧠 Agent Assist (L2 Copilot)",
    "📊 Metrics, Charts & Audit Logs",
    "📋 Process Catalog (YAML)",
])

with tab1:
    st.subheader("User Assist — Self-Service Intake")
    st.caption("1-Click Sample Prompts:")
    s1, s2, s3 = st.columns(3)
    if s1.button("🔓 SAP Account Unlock"):
        st.session_state["sample_prompt"] = "Mera SAP account lock ho gaya hai, unlock kar do"
    if s2.button("🔐 VPN Access Request"):
        st.session_state["sample_prompt"] = "Need VPN access for production environment"
    if s3.button("🧾 Invoice RPA Processing"):
        st.session_state["sample_prompt"] = "Process vendor invoice #INV-9021 in ERP"

    c1, c2 = st.columns([1, 3])
    emp_id = c1.selectbox("Employee ID", ["EMP101", "EMP102", "EMP204", "EMP309"])
    user_text = c2.text_input(
        "Describe your IT / IAM / Finance request",
        value=st.session_state.get("sample_prompt", ""),
        placeholder="e.g., Mera SAP account lock ho gaya hai, unlock kar do",
    )

    if st.button("Submit Request", type="primary"):
        if not user_text.strip():
            st.warning("Please enter a request.")
        else:
            resp = requests.post(f"{API_URL}/tickets", json={"employee_id": emp_id, "text": user_text}, timeout=15)
            if resp.ok:
                data = resp.json()
                st.success(f"Ticket **{data['ticket_id']}** -> **{data['status']}**")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Intent", data["intent"])
                m2.metric("Confidence", f"{data['confidence']*100:.1f}%")
                m3.metric("Sentiment", data["sentiment"])
                m4.metric("Status", data["status"])
            else:
                st.error(resp.text)

with tab2:
    st.subheader("Agent Assist — L2 Copilot & RPA Evidence")
    f1, f2, f3 = st.columns(3)
    status_filter = f1.selectbox("Filter by Status", ["All", "Escalated_L2", "Auto_Resolved", "Approved_Resolved", "Rejected", "RPA_Failed"])
    search_q = f2.text_input("Search Ticket ID / Text / Intent")
    params = {}
    if status_filter != "All":
        params["status"] = status_filter
    if search_q.strip():
        params["q"] = search_q.strip()

    tickets_resp = requests.get(f"{API_URL}/tickets", params=params, timeout=10)
    tickets = tickets_resp.json().get("tickets", []) if tickets_resp.ok else []

    if not tickets:
        st.info("No tickets found matching the current filters.")
    else:
        df = pd.DataFrame(tickets)
        st.dataframe(df[["ticket_id", "employee_id", "intent", "confidence", "sentiment", "status", "created_at"]], use_container_width=True)

        selected_tid = st.selectbox("Select Ticket for Review", df["ticket_id"].tolist())
        detail_resp = requests.get(f"{API_URL}/tickets/{selected_tid}", timeout=10)
        if detail_resp.ok:
            detail = detail_resp.json()
            t = detail["ticket"]
            col_l, col_r = st.columns(2)
            with col_l:
                st.markdown("#### Ticket & Audit Timeline")
                st.write(f"**Request:** {t['request_text']}")
                st.write(f"**Intent:** `{t['intent']}` | **Confidence:** `{t['confidence']:.2f}` | **Status:** `{t['status']}`")
                if detail["audit_timeline"]:
                    st.dataframe(pd.DataFrame(detail["audit_timeline"])[["actor", "action", "details", "created_at"]], use_container_width=True)
            with col_r:
                st.markdown("#### L2 Decision & RPA Controls")
                notes = st.text_area("Reviewer Notes", placeholder="Enter approval or rejection notes...")
                b1, b2, b3 = st.columns(3)
                if b1.button("✅ Approve & Run RPA"):
                    r = requests.post(f"{API_URL}/tickets/{selected_tid}/approve", json={"reviewer": "L2_Agent", "notes": notes}, timeout=15)
                    st.toast(f"Approved: {r.json().get('status')}" if r.ok else r.text)
                if b2.button("❌ Reject"):
                    r = requests.post(f"{API_URL}/tickets/{selected_tid}/reject", json={"reviewer": "L2_Agent", "notes": notes}, timeout=10)
                    st.toast(f"Rejected: {r.json().get('status')}" if r.ok else r.text)
                if b3.button("🔄 Retry RPA"):
                    r = requests.post(f"{API_URL}/tickets/{selected_tid}/retry", timeout=15)
                    st.toast(f"Retried: {r.json().get('status')}" if r.ok else r.text)

                if t.get("screenshot_path"):
                    img_name = Path(t["screenshot_path"]).name
                    st.image(f"{API_URL}/screenshots/{img_name}", caption=f"RPA Evidence: {img_name}", use_container_width=True)

with tab3:
    st.subheader("Metrics, Charts & Audit Exports")
    m_resp = requests.get(f"{API_URL}/metrics", timeout=10)
    if m_resp.ok:
        m = m_resp.json()
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Tickets", m["total_tickets"])
        k2.metric("Resolved Tickets", m["resolved_tickets"])
        k3.metric("Escalated (L2)", m["escalated_tickets"])
        k4.metric("Automation Rate", f"{m['automation_rate']}%")

    all_resp = requests.get(f"{API_URL}/tickets", params={"limit": 500}, timeout=10)
    all_tickets = all_resp.json().get("tickets", []) if all_resp.ok else []
    if all_tickets:
        df_all = pd.DataFrame(all_tickets)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### Tickets by Intent")
            st.bar_chart(df_all["intent"].value_counts())
        with c2:
            st.markdown("#### Tickets by Sentiment")
            st.bar_chart(df_all["sentiment"].value_counts())

        csv_data = df_all.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Export Tickets CSV", data=csv_data, file_name="autodesk_tickets.csv", mime="text/csv")

with tab4:
    st.subheader("YAML Process Catalog")
    p_resp = requests.get(f"{API_URL}/processes", timeout=10)
    procs = p_resp.json().get("processes", []) if p_resp.ok else []
    for proc in procs:
        with st.expander(f"{proc.get('process_id', 'Process')} ({proc.get('_file', '')})"):
            st.code(yaml.safe_dump(proc, sort_keys=False), language="yaml")

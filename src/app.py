"""
app.py
------
NetSage AI - Streamlit Operations Dashboard.

Run locally:   python -m streamlit run src/app.py   (from the project root folder)
"""
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src import engine  # noqa: E402

CASES_PATH = BASE_DIR / "data" / "cases.csv"
AUDIT_LOG_PATH = BASE_DIR / "docs" / "model_audit_log.md"

st.set_page_config(page_title="NetSage AI", page_icon="🛠️", layout="wide")


@st.cache_data
def load_cases():
    return pd.read_csv(CASES_PATH)


def log_decision(case_id, concept_tag, diagnosis, decision, note=""):
    AUDIT_LOG_PATH.parent.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = (
        f"| {timestamp} | {case_id} | {concept_tag} | {diagnosis.get('source')} "
        f"| {diagnosis.get('confidence', 0):.2f} | {decision} | {note} |\n"
    )
    if not AUDIT_LOG_PATH.exists():
        AUDIT_LOG_PATH.write_text(
            "# NetSage AI - Model Audit Log\n\n"
            "| Timestamp | Case | Concept | Source | Confidence | Decision | Note |\n"
            "|---|---|---|---|---|---|---|\n"
        )
    with open(AUDIT_LOG_PATH, "a") as f:
        f.write(line)


def read_audit_log_df():
    if not AUDIT_LOG_PATH.exists():
        return pd.DataFrame(columns=["Timestamp", "Case", "Concept", "Source", "Confidence", "Decision", "Note"])
    lines = AUDIT_LOG_PATH.read_text().splitlines()
    rows = [l for l in lines if l.startswith("|") and "---" not in l and "Timestamp" not in l]
    data = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    if not data:
        return pd.DataFrame(columns=["Timestamp", "Case", "Concept", "Source", "Confidence", "Decision", "Note"])
    return pd.DataFrame(data, columns=["Timestamp", "Case", "Concept", "Source", "Confidence", "Decision", "Note"])


st.sidebar.title("🛠️ NetSage AI")
st.sidebar.caption("Automated Network Diagnostic Platform")

cases_df = load_cases()
case_id = st.sidebar.selectbox("Select a case", cases_df["case_id"])
case = cases_df[cases_df["case_id"] == case_id].iloc[0].to_dict()

page = st.sidebar.radio("View", ["Diagnose a case", "Dashboard / Audit Log"])

if page == "Diagnose a case":
    st.title(f"Case {case['case_id']} — {case['concept_tag']}")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Symptom")
        st.write(case["symptom"])
        st.subheader("Topology Note")
        st.write(case["topology_note"])
        st.subheader("Severity")
        st.write(case["severity"])
    with col2:
        st.subheader("Show Command Output")
        st.code(case["show_outputs"], language="text")

    st.divider()

    if st.button("🔍 Run Diagnostic", type="primary"):
        with st.spinner("Running deterministic checker, then AI if needed..."):
            diagnosis = engine.diagnose_case(case)
        st.session_state["diagnosis"] = diagnosis
        st.session_state["diagnosed_case_id"] = case_id

    if st.session_state.get("diagnosis") and st.session_state.get("diagnosed_case_id") == case_id:
        d = st.session_state["diagnosis"]
        st.subheader("📋 Diagnosis")

        badge = "🟢 Rule Engine (deterministic)" if d["source"] == "rule_engine" else "🤖 AI Model"
        st.caption(f"Source: {badge}")

        c1, c2, c3 = st.columns(3)
        c1.metric("OSI Layer", d.get("osi_layer", "Unknown"))
        c2.metric("Confidence", f"{d.get('confidence', 0):.0%}")
        c3.metric("Next Command", d.get("next_command", "N/A"))

        st.markdown(f"**Root Cause:** {d.get('root_cause', '')}")
        st.markdown(f"**Evidence:** `{d.get('evidence', '')}`")

        st.markdown("**Proposed Fix Steps:**")
        edited_steps = st.text_area(
            "Edit the commands below if needed before approving:",
            value="\n".join(d.get("fix_steps", [])),
            height=140,
        )

        st.markdown("**Compare with expected fault (ground truth):**")
        st.info(case["expected_fault"])

        st.divider()
        st.subheader("👤 Human Review Decision")
        bcol1, bcol2, bcol3 = st.columns(3)

        if bcol1.button("✅ Approve & Deploy"):
            log_decision(case_id, case["concept_tag"], d, "Accepted", "Approved as-is")
            st.success("Approved. Fix steps logged as deployed to the lab.")

        if bcol2.button("✏️ Edit Commands & Deploy"):
            log_decision(case_id, case["concept_tag"], d, "Edited", edited_steps.replace("\n", "; "))
            st.success("Edited commands logged and marked as deployed.")

        if bcol3.button("❌ Reject"):
            log_decision(case_id, case["concept_tag"], d, "Rejected", "Diagnosis did not match ground truth")
            st.warning("Rejected. Flagged as a false positive in the audit log.")

else:
    st.title("📊 Dashboard & Audit Log")

    log_df = read_audit_log_df()

    if log_df.empty:
        st.info("No cases reviewed yet. Go to 'Diagnose a case' and run + approve/edit/reject at least one.")
    else:
        total = len(log_df)
        accepted = (log_df["Decision"] == "Accepted").sum()
        edited = (log_df["Decision"] == "Edited").sum()
        rejected = (log_df["Decision"] == "Rejected").sum()
        agreement_rate = (accepted / total * 100) if total else 0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Reviewed", total)
        m2.metric("Accepted", accepted)
        m3.metric("Edited", edited)
        m4.metric("Rejected", rejected)

        st.metric("Agreement Rate (Accepted / Total)", f"{agreement_rate:.1f}%")

        st.subheader("Counts by Issue Type")
        st.bar_chart(log_df["Concept"].value_counts())

        st.subheader("Full Audit Log")
        st.dataframe(log_df, width="stretch")

    st.subheader("Dataset Overview")
    st.bar_chart(cases_df["concept_tag"].value_counts())

from __future__ import annotations

import requests
import streamlit as st

API_URL = st.sidebar.text_input("API URL", "http://localhost:8000")

st.set_page_config(page_title="Banking Analyst AI Copilot", layout="wide")
st.title("Banking Analyst AI Copilot")

question = st.text_area(
    "Question",
    "Compare JPMorgan and Bank of America's deposit trends, credit loss provisions, "
    "and liquidity risk over the last 4 quarters. Cite filings and generate a short risk memo.",
    height=120,
)
generate_report = st.checkbox("Generate risk memo", value=True)

if st.button("Run analysis", type="primary"):
    with st.spinner("Planning, retrieving evidence, and applying guardrails..."):
        response = requests.post(
            f"{API_URL.rstrip('/')}/ask",
            json={"question": question, "generate_report": generate_report},
            timeout=120,
        )
    response.raise_for_status()
    payload = response.json()
    st.subheader("Answer")
    st.write(payload["answer"])
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Confidence", f"{payload['confidence']:.2f}")
        st.json(payload["guardrails"])
    with col_b:
        st.subheader("Planner Trace")
        st.json(payload["plan"])
    st.subheader("Citations")
    st.dataframe(payload["citations"], use_container_width=True)
    if payload.get("report_markdown"):
        st.subheader("Risk Memo")
        st.markdown(payload["report_markdown"])

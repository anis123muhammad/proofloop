import json
import os
from pathlib import Path

import requests
import streamlit as st

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

MOCK_PATH = Path(__file__).resolve().parent.parent / "data" / "mock_response.json"
try:
    SECRET_BACKEND_URL = st.secrets["BACKEND_URL"]
except Exception:
    SECRET_BACKEND_URL = None
BACKEND_URL = SECRET_BACKEND_URL or os.getenv("BACKEND_URL", "http://localhost:8000")
USE_MOCK = os.getenv("USE_MOCK") == "1"
RISK_BADGE = {"low": ":green[LOW]", "medium": ":orange[MEDIUM]", "high": ":red[HIGH]"}

def load_mock_result():
    return json.loads(MOCK_PATH.read_text(encoding="utf-8"))

def show_list(title, items, empty_text="None"):
    st.markdown(f"**{title}**")
    st.markdown("\n".join(f"- {item}" for item in items) if items else empty_text)

def money(amount, currency):
    return f"{currency} {amount:,.0f}"

def show_extractor(data):
    st.header("1. Extractor")
    col1, col2 = st.columns(2)
    with col1:
        show_list("Deliverables", data["deliverables"])
        show_list("Deadlines", data["deadlines"])
    with col2:
        st.markdown("**Budget mentioned**")
        st.write(data["budget_mentioned"] or "Not mentioned")
        show_list("Hidden requirements", data["hidden_requirements"])

def show_auditor(data):
    st.header("2. Auditor")
    st.markdown(f"**Risk level:** {RISK_BADGE.get(data['risk_level'], data['risk_level'])}")
    col1, col2 = st.columns(2)
    with col1:
        show_list("Scope creep risks", data["scope_creep_risks"])
        show_list("Missing terms", data["missing_terms"])
    with col2:
        show_list("Pricing traps", data["pricing_traps"])
        show_list("Scam flags", data["scam_flags"], "No scam flags found")

def show_draft(data):
    st.header("3. Drafter")
    currency = data["currency"]
    rows = [{"Description": x["description"], "Quantity": x["quantity"], f"Unit price ({currency})": x["unit_price"], f"Total ({currency})": x["total"]} for x in data["line_items"]]
    st.dataframe(rows, width="stretch", hide_index=True)
    col1, col2 = st.columns(2)
    col1.metric("Subtotal", money(data["subtotal"], currency))
    col2.metric("Total", money(data["total"], currency))
    show_list("Terms", data["terms"])

def show_critic(data):
    st.header("4. Critic")
    (st.success if data["passed"] else st.warning)(f"{'Passed' if data['passed'] else 'Did not pass'} after {data['rounds']} round(s)")
    show_list("Issues found", data["issues_found"], "No issues found")

def response_data(response):
    if response.ok:
        return response.json()
    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text
    st.error(str(detail))
    return None

def api_error():
    st.error(f"Backend not reachable at {BACKEND_URL}")

def approve(result, decision, edited_email=None):
    try:
        response = requests.post(f"{BACKEND_URL}/approve", json={"run_id": result["run_id"], "decision": decision, "edited_email": edited_email}, timeout=120)
        data = response_data(response)
        if data:
            st.success(data.get("message", "Request completed."))
    except requests.RequestException:
        api_error()

def show_reply_and_actions(result):
    st.header("5. Reply email")
    edited = st.text_area("Review and edit the reply before sending", value=result["draft"]["reply_email"], height=320, key=f"email_{result['run_id']}")
    col1, col2, col3 = st.columns(3)
    if col1.button("Approve", type="primary", width="stretch"):
        approve(result, "approve")
    if col2.button("Edit", width="stretch"):
        approve(result, "edit", edited)
    if col3.button("Reject", width="stretch"):
        approve(result, "reject")

def quote_text(result):
    draft = result["draft"]
    lines = ["Quote", "", "Line items:"] + [f"- {x['description']}: {draft['currency']} {x['total']:,.0f}" for x in draft["line_items"]]
    return "\n".join(lines + ["", f"Total: {money(draft['total'], draft['currency'])}", "", "Terms:", *[f"- {x}" for x in draft["terms"]], "", "Email:", draft["reply_email"]])

def run_request(text, source):
    if USE_MOCK:
        return load_mock_result()
    try:
        with st.spinner("Analyzing inquiry..."):
            return response_data(requests.post(f"{BACKEND_URL}/run", json={"text": text, "source": source}, timeout=120))
    except requests.RequestException:
        api_error()
        return None

def main():
    st.set_page_config(page_title="ProofLoop", page_icon="📄", layout="wide")
    st.title("ProofLoop")
    st.caption("Turn a messy client inquiry into a safe, ready-to-send quote.")
    st.subheader("Client inquiry")
    source = st.selectbox("Source", ["email", "whatsapp"])
    text = st.text_area("Paste the inquiry", height=180, placeholder="Paste an email or WhatsApp message here")
    pdf = st.file_uploader("Or upload a PDF", type=["pdf"])
    if st.button("Run", type="primary"):
        if pdf is not None and not text.strip():
            if USE_MOCK:
                st.session_state.result = load_mock_result()
            else:
                try:
                    with st.spinner("Analyzing PDF..."):
                        response = requests.post(f"{BACKEND_URL}/run-pdf", files={"file": (pdf.name, pdf.getvalue(), "application/pdf")}, timeout=120)
                    if response.status_code == 404:
                        st.warning("PDF input will be available soon")
                    else:
                        st.session_state.result = response_data(response)
                except requests.RequestException:
                    api_error()
        elif not text.strip():
            st.warning("Paste an inquiry or upload a PDF first.")
        else:
            st.session_state.result = run_request(text, source)
    result = st.session_state.get("result")
    if result:
        st.divider()
        st.caption(f"Run ID: {result['run_id']} · Status: {result['status']}")
        show_extractor(result["extractor"])
        st.divider(); show_auditor(result["auditor"])
        st.divider(); show_draft(result["draft"])
        st.download_button("Download quote (.txt)", quote_text(result), file_name=f"{result['run_id']}.txt", mime="text/plain")
        st.divider(); show_critic(result["critic"])
        st.divider(); show_reply_and_actions(result)

main()

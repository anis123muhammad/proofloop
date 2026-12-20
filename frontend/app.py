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
RISK_BADGE = {"low": "LOW", "medium": "MEDIUM", "high": "HIGH"}


def inject_styles():
    stylesheet = Path(__file__).parent / "assets" / "style.css"
    st.markdown(f"<style>{stylesheet.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def load_mock_result():
    return json.loads(MOCK_PATH.read_text(encoding="utf-8"))


def show_list(title, items, empty_text="None"):
    st.markdown(f"**{title}**")
    if items:
        st.markdown("\n".join(f"- {item}" for item in items))
    else:
        st.caption(empty_text)


def money(amount, currency):
    return f"{currency} {amount:,.0f}"


def section_heading(number, title, subtitle):
    st.markdown(f'<div class="section-heading"><span class="stage">{number}</span><h2>{title}</h2></div><div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def show_extractor(data):
    section_heading("01", "Extractor", "What the client is asking for, including requirements between the lines.")
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            show_list("Deliverables", data["deliverables"])
        with st.container(border=True):
            show_list("Deadlines", data["deadlines"])
    with col2:
        with st.container(border=True):
            st.markdown("**Budget mentioned**")
            st.write(data["budget_mentioned"] or "Not mentioned")
        with st.container(border=True):
            show_list("Hidden requirements", data["hidden_requirements"])


def show_auditor(data):
    section_heading("02", "Auditor", "Risk signals and missing commercial terms to resolve before quoting.")
    level = data["risk_level"]
    st.markdown(f'<div class="card"><div class="card-title">Overall risk level</div><span class="risk risk-{level}">{RISK_BADGE.get(level, level.upper())}</span></div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True): show_list("Scope creep risks", data["scope_creep_risks"])
        with st.container(border=True): show_list("Missing terms", data["missing_terms"])
    with col2:
        with st.container(border=True): show_list("Pricing traps", data["pricing_traps"])
        with st.container(border=True):
            if data["scam_flags"]:
                st.error("**Scam flags detected**\n\n" + "\n".join(f"- {x}" for x in data["scam_flags"]))
            else:
                show_list("Scam flags", [], "No scam flags found")


def show_draft(data):
    section_heading("03", "Drafter", "A transparent quote your client can understand and approve.")
    currency = data["currency"]
    rows = [{"Description": x["description"], "Qty": x["quantity"], f"Unit price ({currency})": x["unit_price"], f"Total ({currency})": x["total"]} for x in data["line_items"]]
    st.dataframe(rows, width="stretch", hide_index=True)
    col1, col2, col3 = st.columns(3)
    col1.metric("Line items", len(rows))
    col2.metric("Subtotal", money(data["subtotal"], currency))
    col3.metric("Total", money(data["total"], currency))
    with st.container(border=True): show_list("Terms", data["terms"])


def show_critic(data):
    section_heading("04", "Critic", "A final quality check before the quote leaves your desk.")
    if data["passed"]:
        st.success(f"Quote passed review after {data['rounds']} round(s)")
    else:
        st.warning(f"Quote needs attention after {data['rounds']} round(s)")
    with st.container(border=True): show_list("Issues found", data["issues_found"], "No issues found - this quote is ready for review.")


def response_data(response):
    if response.ok:
        return response.json()
    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text
    detail = str(detail)
    if "Could not resolve authentication" in detail or "API key" in detail:
        detail = "Backend AI authentication is not configured. Set LLM_API_KEY or GEMINI_API_KEY in the backend environment."
    st.error(detail)
    return None


def api_error():
    st.error(f"Backend not reachable at {BACKEND_URL}")


def approve(result, decision, edited_email=None):
    try:
        response = requests.post(f"{BACKEND_URL}/approve", json={"run_id": result["run_id"], "decision": decision, "edited_email": edited_email}, timeout=120)
        data = response_data(response)
        if data: st.success(data.get("message", "Request completed."))
    except requests.RequestException:
        api_error()


def show_reply_and_actions(result):
    section_heading("05", "Reply email", "Review the message, make changes, then choose how to proceed.")
    st.markdown('<div class="email-box">', unsafe_allow_html=True)
    edited = st.text_area("To: Client inquiry contact", value=result["draft"]["reply_email"], height=320, key=f"email_{result['run_id']}", label_visibility="visible")
    st.markdown('</div>', unsafe_allow_html=True)
    st.caption("This email remains editable until you approve or send your decision.")
    col1, col2, col3 = st.columns(3)
    if col1.button("Approve", type="primary", width="stretch"): approve(result, "approve")
    if col2.button("Edit", width="stretch"): approve(result, "edit", edited)
    if col3.button("Reject", width="stretch"): approve(result, "reject")


def quote_text(result):
    draft = result["draft"]
    lines = ["ProofLoop Quote", "", "Line items:"] + [f"- {x['description']}: {draft['currency']} {x['total']:,.0f}" for x in draft["line_items"]]
    return "\n".join(lines + ["", f"Total: {money(draft['total'], draft['currency'])}", "", "Terms:", *[f"- {x}" for x in draft["terms"]], "", "Email:", draft["reply_email"]])


def run_request(text, source):
    if USE_MOCK: return load_mock_result()
    try:
        with st.spinner("ProofLoop is analyzing the inquiry..."):
            return response_data(requests.post(f"{BACKEND_URL}/run", json={"text": text, "source": source}, timeout=120))
    except requests.RequestException:
        api_error(); return None


def main():
    st.set_page_config(page_title="ProofLoop", page_icon="P", layout="wide", initial_sidebar_state="expanded")
    inject_styles()
    with st.sidebar:
        st.markdown('<div class="brand"><span class="brand-mark">P</span><span class="brand-name">ProofLoop</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="side-label">Workspace</div>', unsafe_allow_html=True)
        st.button("+  New Analysis", width="stretch")
        st.button("History", width="stretch")
        st.button("Settings", width="stretch")
        st.markdown("<br><br><div style='color:#8fa8d7;font-size:12px'>AI quote safety workspace<br>API connected when configured</div>", unsafe_allow_html=True)
    st.markdown('<div class="hero"><div class="eyebrow">AI-powered quote safety</div><h1>Turn messy inquiries into safe quotes.</h1><p>From messy client inquiries to safe, professional quotes.</p><div class="workflow"><span>Inquiry</span><b>-&gt;</b><span>Extractor</span><b>-&gt;</b><span>Auditor</span><b>-&gt;</b><span>Drafter</span><b>-&gt;</b><span>Critic</span><b>-&gt;</b><span>Reply</span></div></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading"><span class="stage">START</span><h2>New analysis</h2></div>', unsafe_allow_html=True)
    source = st.selectbox("Inquiry source", ["email", "whatsapp", "social_media"], format_func=lambda x: "Social Media" if x == "social_media" else x.title())
    text = st.text_area("Client inquiry", height=150, placeholder="Paste an email or WhatsApp message here...")
    pdf = st.file_uploader("Or upload a PDF", type=["pdf"], help="PDF inquiries are sent to the backend for extraction.")
    if st.button("Run analysis", type="primary", width="stretch"):
        if pdf is not None and not text.strip():
            if USE_MOCK: st.session_state.result = load_mock_result()
            else:
                try:
                    with st.spinner("ProofLoop is reading the PDF..."):
                        response = requests.post(f"{BACKEND_URL}/run-pdf", files={"file": (pdf.name, pdf.getvalue(), "application/pdf")}, timeout=120)
                    if response.status_code == 404: st.warning("PDF input will be available soon")
                    else: st.session_state.result = response_data(response)
                except requests.RequestException: api_error()
        elif not text.strip():
            st.warning("Paste an inquiry or upload a PDF to begin.")
        else:
            st.session_state.result = run_request(text, source)
    result = st.session_state.get("result")
    if not result:
        st.markdown('<div class="empty"><div class="empty-icon">*</div><b>Ready when you are</b><br>Paste an inquiry or upload a PDF to begin.</div>', unsafe_allow_html=True)
        return
    st.caption(f"Run ID: {result['run_id']}  |  Status: {result['status']}")
    show_extractor(result["extractor"])
    show_auditor(result["auditor"])
    show_draft(result["draft"])
    st.download_button("Download quote (.txt)", quote_text(result), file_name=f"{result['run_id']}.txt", mime="text/plain")
    show_critic(result["critic"])
    show_reply_and_actions(result)


main()

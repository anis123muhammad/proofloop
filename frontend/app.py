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

ROOT = Path(__file__).resolve().parent.parent
MOCK_PATH = ROOT / "data" / "mock_response.json"
SAMPLE_DIR = ROOT / "data" / "sample_inquiries"
try:
    SECRET_BACKEND_URL = st.secrets["BACKEND_URL"]
except Exception:
    SECRET_BACKEND_URL = None
BACKEND_URL = SECRET_BACKEND_URL or os.getenv("BACKEND_URL", "http://localhost:8000")
USE_MOCK = os.getenv("USE_MOCK") == "1"


def inject_styles():
    st.markdown("""
    <style>
    .pl-hero { background: #0F1B2D; color: #F4F1EA; border-radius: 12px; padding: 24px 28px; margin-bottom: 18px; }
    .pl-hero h1, .pl-hero p, .pl-hero small { color: #F4F1EA; margin: 0; }
    .pl-hero h1 { font-size: 30px; margin-bottom: 6px; }
    .pl-hero p { font-size: 15px; }
    .pl-hero small { color: #D6E4F5; }
    .risk-badge { display: inline-block; border-radius: 999px; padding: 6px 12px; font-weight: 700; font-size: 13px; }
    .risk-low { background: #D1FAE5; color: #065F46; }
    .risk-medium { background: #FEF3C7; color: #92400E; }
    .risk-high { background: #FEE2E2; color: #991B1B; }
    .health-ok { background: #D1FAE5; color: #065F46; border-radius: 8px; padding: 8px 10px; font-weight: 600; }
    .health-error { background: #FEE2E2; color: #991B1B; border-radius: 8px; padding: 8px 10px; font-weight: 600; }
    .agent-note { background: #E8F0FA; color: #18324F; border-radius: 8px; padding: 10px; margin: 4px 0; }
    </style>
    """, unsafe_allow_html=True)


def load_mock_result():
    return json.loads(MOCK_PATH.read_text(encoding="utf-8"))


def sample_options():
    files = sorted(SAMPLE_DIR.glob("*.txt")) if SAMPLE_DIR.exists() else []
    return {"Choose a sample inquiry": None, **{file.name: file for file in files}}


def load_selected_sample():
    selected = st.session_state.get("sample_inquiry")
    path = sample_options().get(selected)
    if path:
        st.session_state.inquiry_text = path.read_text(encoding="utf-8")


def flatten_detail(detail):
    if isinstance(detail, str):
        return detail
    if isinstance(detail, list):
        messages = []
        for item in detail:
            messages.append(item.get("msg", "") if isinstance(item, dict) else flatten_detail(item))
        return "; ".join(str(message) for message in messages if message)
    if isinstance(detail, dict):
        if detail.get("msg"):
            return str(detail["msg"])
        return "; ".join(f"{key}: {flatten_detail(value)}" for key, value in detail.items())
    return str(detail)


def response_data(response):
    if response.ok:
        return response.json()
    try:
        detail = response.json().get("detail", response.text)
    except (ValueError, AttributeError):
        detail = response.text
    message = flatten_detail(detail).strip() or f"Request failed with status {response.status_code}."
    if "Could not resolve authentication" in message or "API key" in message:
        message = "Backend AI authentication is not configured."
    st.error(message)
    return None


def api_error():
    st.error(f"Backend not reachable at {BACKEND_URL}")


def check_backend():
    if USE_MOCK:
        return True
    try:
        return requests.get(f"{BACKEND_URL}/health", timeout=5).ok
    except requests.RequestException:
        return False


def money(amount, currency):
    return f"{currency} {amount:,.0f}"


def show_items(title, items):
    if not items:
        return
    st.markdown(f"**{title}**")
    for item in items:
        st.markdown(f"- {item}")


def run_request(text, source):
    if USE_MOCK:
        return load_mock_result()
    try:
        with st.spinner("Agents are working..."):
            response = requests.post(f"{BACKEND_URL}/run", json={"text": text, "source": source}, timeout=120)
        return response_data(response)
    except requests.RequestException:
        api_error()
        return None


def run_pdf(pdf):
    if USE_MOCK:
        return load_mock_result()
    try:
        with st.spinner("Agents are working..."):
            response = requests.post(
                f"{BACKEND_URL}/run-pdf",
                files={"file": (pdf.name, pdf.getvalue(), "application/pdf")},
                timeout=120,
            )
        return response_data(response)
    except requests.RequestException:
        api_error()
        return None


def approve(result, decision, edited_email=None):
    try:
        response = requests.post(
            f"{BACKEND_URL}/approve",
            json={"run_id": result["run_id"], "decision": decision, "edited_email": edited_email},
            timeout=120,
        )
        data = response_data(response)
        if data:
            message = data.get("message", "Decision saved.")
            if decision == "approve":
                st.success(message)
            elif decision == "edit":
                st.info(message)
            else:
                st.warning(message)
    except requests.RequestException:
        api_error()


def quote_text(result):
    draft = result["draft"]
    lines = ["ProofLoop Quote", "", "Line items:"]
    lines.extend(f"- {item['description']}: {money(item['total'], draft['currency'])}" for item in draft["line_items"])
    lines.extend(["", f"Total: {money(draft['total'], draft['currency'])}", "", "Terms:"])
    lines.extend(f"- {term}" for term in draft["terms"])
    lines.extend(["", "Email:", draft["reply_email"]])
    return "\n".join(lines)


def show_results(result):
    auditor = result["auditor"]
    draft = result["draft"]
    critic = result["critic"]
    risk = auditor["risk_level"]
    st.subheader("Analysis results")
    badge_col, metrics_col = st.columns([1, 3])
    with badge_col:
        st.markdown(f'<span class="risk-badge risk-{risk}">{risk.title()} risk</span>', unsafe_allow_html=True)
    with metrics_col:
        metric_cols = st.columns(4)
        metric_cols[0].metric("Currency", draft["currency"])
        metric_cols[1].metric("Total", money(draft["total"], draft["currency"]))
        metric_cols[2].metric("Critic passed", "Yes" if critic["passed"] else "No")
        metric_cols[3].metric("Review rounds", critic["rounds"])

    extracted, audit, quote, reply = st.tabs(["Extracted", "Audit", "Quote", "Reply email"])
    with extracted:
        col1, col2 = st.columns(2)
        with col1:
            show_items("Deliverables", result["extractor"]["deliverables"])
            show_items("Deadlines", result["extractor"]["deadlines"])
        with col2:
            st.metric("Budget mentioned", result["extractor"]["budget_mentioned"] or "Not mentioned")
            show_items("Hidden requirements", result["extractor"]["hidden_requirements"])
    with audit:
        col1, col2 = st.columns(2)
        with col1:
            show_items("Scope creep", auditor["scope_creep_risks"])
            show_items("Missing terms", auditor["missing_terms"])
        with col2:
            show_items("Pricing traps", auditor["pricing_traps"])
            show_items("Scam flags", auditor["scam_flags"])
        if not any(auditor[key] for key in ("scope_creep_risks", "missing_terms", "pricing_traps", "scam_flags")):
            st.success("No audit issues found.")
    with quote:
        rows = [{"Item": item["description"], "Qty": item["quantity"], "Unit price": money(item["unit_price"], draft["currency"]), "Total": money(item["total"], draft["currency"])} for item in draft["line_items"]]
        if rows:
            st.dataframe(rows, width="stretch", hide_index=True)
        else:
            st.info("No quotation items were issued.")
        total_cols = st.columns(2)
        total_cols[0].metric("Subtotal", money(draft["subtotal"], draft["currency"]))
        total_cols[1].metric("Total", money(draft["total"], draft["currency"]))
        show_items("Terms", draft["terms"])
    with reply:
        edited = st.text_area("Client reply", value=draft["reply_email"], height=300, key=f"email_{result['run_id']}")
        action_cols = st.columns(3)
        if action_cols[0].button("Approve", type="primary", width="stretch"):
            approve(result, "approve")
        if action_cols[1].button("Edit", width="stretch"):
            approve(result, "edit", edited)
        if action_cols[2].button("Reject", width="stretch"):
            approve(result, "reject")
    st.download_button("Download quote (.txt)", quote_text(result), file_name=f"{result['run_id']}.txt", mime="text/plain")


def main():
    st.set_page_config(page_title="ProofLoop", page_icon="P", layout="wide")
    inject_styles()
    st.markdown('<div class="pl-hero"><h1>ProofLoop</h1><p>Turn messy inquiries into ready-to-send quotes.</p><small>AI-assisted extraction, risk review, quotation drafting, and final reply preparation.</small></div>', unsafe_allow_html=True)
    with st.sidebar:
        st.header("ProofLoop")
        if check_backend():
            st.markdown('<div class="health-ok">Backend online</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="health-error">Backend unavailable</div>', unsafe_allow_html=True)
        st.subheader("Load sample inquiry")
        st.selectbox("Sample", list(sample_options()), key="sample_inquiry", on_change=load_selected_sample)
        st.subheader("How it works")
        st.markdown("1. **Extractor** - finds requirements\n2. **Auditor** - checks risks\n3. **Drafter** - builds the quote\n4. **Critic** - reviews the result")

    st.subheader("New inquiry")
    input_col, intro_col = st.columns([2, 1])
    with input_col:
        source = st.selectbox("Source", ["email", "whatsapp"], format_func=str.title)
        text = st.text_area("Client inquiry", height=220, key="inquiry_text", placeholder="Paste an email or WhatsApp message here...")
        pdf = st.file_uploader("Optional PDF inquiry", type=["pdf"])
        generate = st.button("Generate Quote", type="primary", width="stretch")
    with intro_col:
        st.info("Choose a sample from the sidebar or paste a real client inquiry. The four agents will return a structured quote for your review.")
        st.markdown('<div class="agent-note"><b>Input sources</b><br>Email, WhatsApp, or PDF upload</div>', unsafe_allow_html=True)
        st.markdown('<div class="agent-note"><b>Output</b><br>Risk-aware quote and editable reply email</div>', unsafe_allow_html=True)

    if generate:
        if pdf is not None and not text.strip():
            st.session_state.result = run_pdf(pdf)
        elif not text.strip():
            st.warning("Paste an inquiry or upload a PDF to begin.")
        else:
            st.session_state.result = run_request(text, source)
    result = st.session_state.get("result")
    if result:
        show_results(result)
    else:
        st.info("Your quote results will appear here after you generate an analysis.")


main()

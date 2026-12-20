"""ProofLoop Streamlit UI (issue 6).

Runs on data/mock_response.json for now. Issue 7 replaces the mock with
calls to POST /run and POST /approve.

Start it with:  streamlit run frontend/app.py
"""

import json
from pathlib import Path

import streamlit as st

MOCK_PATH = Path(__file__).resolve().parent.parent / "data" / "mock_response.json"

RISK_BADGE = {
    "low": ":green[LOW]",
    "medium": ":orange[MEDIUM]",
    "high": ":red[HIGH]",
}


def load_mock_result() -> dict:
    with MOCK_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def show_list(title: str, items: list[str], empty_text: str = "None") -> None:
    st.markdown(f"**{title}**")
    if items:
        st.markdown("\n".join(f"- {item}" for item in items))
    else:
        st.caption(empty_text)


def money(amount: float, currency: str) -> str:
    return f"{currency} {amount:,.0f}"


def show_extractor(data: dict) -> None:
    st.header("1. Extractor")
    col1, col2 = st.columns(2)
    with col1:
        show_list("Deliverables", data["deliverables"])
        show_list("Deadlines", data["deadlines"])
    with col2:
        st.markdown("**Budget mentioned**")
        st.write(data["budget_mentioned"] or "Not mentioned")
        show_list("Hidden requirements", data["hidden_requirements"])


def show_auditor(data: dict) -> None:
    st.header("2. Auditor")
    st.markdown(f"**Risk level:** {RISK_BADGE.get(data['risk_level'], data['risk_level'])}")
    col1, col2 = st.columns(2)
    with col1:
        show_list("Scope creep risks", data["scope_creep_risks"])
        show_list("Missing terms", data["missing_terms"])
    with col2:
        show_list("Pricing traps", data["pricing_traps"])
        if data["scam_flags"]:
            st.error("Scam flags:\n\n" + "\n".join(f"- {flag}" for flag in data["scam_flags"]))
        else:
            show_list("Scam flags", [], "No scam flags found")


def show_draft(data: dict) -> None:
    st.header("3. Drafter")
    currency = data["currency"]
    rows = [
        {
            "Description": item["description"],
            "Quantity": item["quantity"],
            f"Unit price ({currency})": item["unit_price"],
            f"Total ({currency})": item["total"],
        }
        for item in data["line_items"]
    ]
    st.dataframe(rows, width="stretch", hide_index=True)

    col1, col2 = st.columns(2)
    col1.metric("Subtotal", money(data["subtotal"], currency))
    col2.metric("Total", money(data["total"], currency))

    show_list("Terms", data["terms"])


def show_critic(data: dict) -> None:
    st.header("4. Critic")
    if data["passed"]:
        st.success(f"Passed after {data['rounds']} round(s)")
    else:
        st.warning(f"Did not pass after {data['rounds']} round(s)")
    show_list("Issues found", data["issues_found"], "No issues found")


def show_reply_and_actions(result: dict) -> None:
    st.header("5. Reply email")
    edited_email = st.text_area(
        "Review and edit the reply before sending",
        value=result["draft"]["reply_email"],
        height=320,
        key=f"email_{result['run_id']}",
    )

    col1, col2, col3 = st.columns(3)
    # No API yet (issue 7 wires these to POST /approve).
    if col1.button("Approve", type="primary", width="stretch"):
        st.session_state.decision = ("success", "Quote approved. (Mock: nothing was sent.)")
    if col2.button("Edit", width="stretch"):
        changed = edited_email != result["draft"]["reply_email"]
        note = "Your edited email was saved." if changed else "No changes made to the email yet."
        st.session_state.decision = ("info", f"{note} (Mock: nothing was sent.)")
    if col3.button("Reject", width="stretch"):
        st.session_state.decision = ("error", "Quote rejected. (Mock: nothing was sent.)")

    if st.session_state.get("decision"):
        kind, message = st.session_state.decision
        getattr(st, kind)(message)


def main() -> None:
    st.set_page_config(page_title="ProofLoop", page_icon="📄", layout="wide")
    st.title("ProofLoop")
    st.caption("Turn a messy client inquiry into a safe, ready-to-send quote.")
    st.info("Demo mode: showing a sample result from data/mock_response.json.")

    st.subheader("Client inquiry")
    source = st.radio("Source", ["email", "whatsapp", "pdf"], horizontal=True)
    text = st.text_area("Paste the inquiry", height=180, placeholder="Paste an email or WhatsApp message here")
    pdf = st.file_uploader("Or upload a PDF", type=["pdf"])

    if st.button("Run", type="primary"):
        if not text.strip() and pdf is None:
            st.warning("Paste an inquiry or upload a PDF first.")
        else:
            # Mock run: the input (text, source, PDF) is ignored until issue 7.
            st.session_state.result = load_mock_result()
            st.session_state.inquiry = {"text": text, "source": source}
            st.session_state.decision = None

    result = st.session_state.get("result")
    if not result:
        return

    st.divider()
    st.caption(f"Run ID: {result['run_id']} · Status: {result['status']}")
    show_extractor(result["extractor"])
    st.divider()
    show_auditor(result["auditor"])
    st.divider()
    show_draft(result["draft"])
    st.divider()
    show_critic(result["critic"])
    st.divider()
    show_reply_and_actions(result)


main()

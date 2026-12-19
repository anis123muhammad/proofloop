from backend.app.schemas import DraftOutput
from backend.app.tools.calculator import line_total, subtotal
from ._base import ask
def run(text, extractor, auditor, issues=None):
    draft = ask("drafter", f"Inquiry: {text}\nExtractor: {extractor.model_dump_json()}\nAuditor: {auditor.model_dump_json()}\nIssues: {issues or []}", DraftOutput)
    for item in draft.line_items: item.total = line_total(item.quantity, item.unit_price)
    draft.subtotal = subtotal(draft.line_items); draft.total = draft.subtotal
    return draft

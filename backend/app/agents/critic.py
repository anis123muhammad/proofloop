from backend.app.schemas import CriticOutput
from ._base import ask
def run(text, extractor, auditor, draft): return ask("critic", f"Inquiry: {text}\nDraft: {draft.model_dump_json()}", CriticOutput)

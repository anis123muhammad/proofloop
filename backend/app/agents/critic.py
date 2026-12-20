from backend.app.schemas import CriticOutput
from ._base import ask


def run(text, extractor, auditor, draft):
    context = (
        f"Inquiry: {text}\n"
        f"Extractor: {extractor.model_dump_json()}\n"
        f"Auditor: {auditor.model_dump_json()}\n"
        f"Draft: {draft.model_dump_json()}"
    )
    return ask("critic", context, CriticOutput)

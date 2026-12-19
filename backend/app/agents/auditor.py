from backend.app.schemas import AuditorOutput
from ._base import ask
def run(text, extractor): return ask("auditor", f"Inquiry: {text}\nExtracted: {extractor.model_dump_json()}", AuditorOutput)

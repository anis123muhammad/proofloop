import json
from pathlib import Path

from backend.app.llm import call_llm
from backend.app.schemas import AuditorOutput
from ._base import parse, prompt

_ROOT = Path(__file__).resolve().parents[3]
_REFERENCE = "\n\nReference material\n\n"
for _name in ("export_checklist.md", "scam_red_flags.md"):
    _path = _ROOT / "docs" / _name
    if _path.exists():
        _REFERENCE += _path.read_text(encoding="utf-8") + "\n\n"

_SYSTEM_PROMPT = prompt("auditor") + _REFERENCE


def run(text, extractor):
    user = f"Inquiry: {text}\nExtracted: {extractor.model_dump_json()}"
    for attempt in range(2):
        try:
            return parse(call_llm(_SYSTEM_PROMPT, user), AuditorOutput)
        except Exception as exc:
            if attempt:
                raise exc

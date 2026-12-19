import json
from pathlib import Path
from backend.app.llm import call_llm
def prompt(name):
    path = Path(__file__).resolve().parents[3] / "prompts" / f"{name}.md"
    return path.read_text(encoding="utf-8") if path.exists() else "Return JSON only, matching the schema."
def parse(text, model):
    text = text.strip()
    if text.startswith("```"): text = text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return model.model_validate(json.loads(text))
def ask(name, user, model):
    for attempt in range(2):
        try: return parse(call_llm(prompt(name), user), model)
        except Exception as exc:
            if attempt: raise exc

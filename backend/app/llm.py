import os
import anthropic
from dotenv import load_dotenv
load_dotenv()
def call_llm(system: str, user: str) -> str:
    client = anthropic.Anthropic(api_key=os.getenv("LLM_API_KEY"))
    response = client.messages.create(model=os.getenv("LLM_MODEL", "claude-sonnet-5-5"), max_tokens=2000, system=system, messages=[{"role":"user", "content":user}])
    return "".join(getattr(block, "text", "") for block in response.content)

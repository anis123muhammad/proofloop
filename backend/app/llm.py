import os
import anthropic
from dotenv import load_dotenv

load_dotenv()


def call_llm(system: str, user: str) -> str:
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()
    model = os.getenv("LLM_MODEL", "claude-sonnet-5-5")

    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is required when LLM_PROVIDER=gemini")
        from google import genai

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=user,
            config=genai.types.GenerateContentConfig(
                system_instruction=system,
                response_mime_type="application/json",
            ),
        )
        return response.text

    if provider != "anthropic":
        raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise RuntimeError("LLM_API_KEY is required when LLM_PROVIDER=anthropic")
    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(model=model, max_tokens=2000, system=system, messages=[{"role": "user", "content": user}])
    return "".join(getattr(block, "text", "") for block in response.content)

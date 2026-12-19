from pathlib import Path

from fastapi import FastAPI

from backend.app.schemas import RunRequest, RunResponse

MOCK_PATH = Path(__file__).resolve().parents[2] / "data" / "mock_response.json"

app = FastAPI(title="ProofLoop")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/run", response_model=RunResponse)
def run(request: RunRequest) -> RunResponse:
    return RunResponse.model_validate_json(MOCK_PATH.read_text(encoding="utf-8"))

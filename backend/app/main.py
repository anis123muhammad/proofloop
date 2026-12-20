from fastapi import FastAPI, File, HTTPException, UploadFile
import pymupdf
from backend.app.pipeline import run_pipeline
from backend.app.schemas import RunRequest, RunResponse, ApproveRequest, ApproveResponse
app = FastAPI(title="ProofLoop")
runs = {}; decisions = {}
@app.get("/health")
def health(): return {"status": "ok"}
@app.post("/run", response_model=RunResponse)
def run(request: RunRequest):
    try:
        result = run_pipeline(request.text, request.source); runs[result.run_id] = result; return result
    except Exception as exc: raise HTTPException(status_code=502, detail=str(exc))
@app.post("/run-pdf", response_model=RunResponse)
def run_pdf(file: UploadFile = File(...)):
    try:
        content = file.file.read()
        with pymupdf.open(stream=content, filetype="pdf") as document:
            text = "\n".join(page.get_text() for page in document).strip()
        if not text:
            raise HTTPException(status_code=422, detail="The uploaded PDF contains no readable text")
        result = run_pipeline(text, "pdf")
        runs[result.run_id] = result
        return result
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))
@app.post("/approve", response_model=ApproveResponse)
def approve(request: ApproveRequest):
    if request.run_id not in runs: raise HTTPException(status_code=404, detail="Unknown run_id")
    decisions[request.run_id] = request
    return ApproveResponse(status={"approve":"approved", "edit":"edited", "reject":"rejected"}[request.decision], message="Decision saved")

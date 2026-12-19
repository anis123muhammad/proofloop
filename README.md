# proofloop
AI Quote &amp; Export Agent for Pakistani SMEs and freelancers. 4 agents (Extractor, Auditor, Drafter, Critic) turn messy client inquiries into safe, ready-to-send quotes, with human approval.


## Run locally

1. `python -m venv .venv`
2. Activate: `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS/Linux)
3. `pip install -r requirements.txt`
4. `uvicorn backend.app.main:app --reload`

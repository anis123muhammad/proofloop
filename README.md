# ProofLoop

AI Quote & Export Agent for Pakistani SMEs, freelancers and exporters. Paste a messy client inquiry (email or WhatsApp) and four AI agents turn it into a safe, ready-to-send quote. A human approves before anything is sent.

## How it works
- Extractor: finds deliverables, deadlines, budget and hidden requirements
- Auditor: flags scope creep, missing terms, pricing traps and scam signals (uses an export checklist and scam red-flag list)
- Drafter: proposes line items, terms and a reply email
- Critic: rechecks the draft; totals are computed by a calculator, never by the AI

## Run locally
1. python -m venv .venv, then activate it
2. pip install -r requirements.txt
3. Copy .env.example to .env and add your key (LLM_PROVIDER=gemini with GEMINI_API_KEY, or anthropic with LLM_API_KEY)
4. uvicorn backend.app.main:app --reload
5. streamlit run frontend/app.py

## Tech stack
Python, FastAPI, Pydantic, Streamlit, Gemini or Claude API

## Team
Muhammad Anis (Team Lead), Emaan Tahir Abbasi, Muhammad Arshad, Abdullah, Abdur Rehman

## Limitations
- PDF input is future work
- Sample inquiries and price list are synthetic; checklists are sample guidelines, not legal advice

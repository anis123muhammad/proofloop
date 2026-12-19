from backend.app import pipeline
def test_pipeline(monkeypatch):
    replies = iter(['{"deliverables":[],"deadlines":[],"budget_mentioned":null,"hidden_requirements":[]}', '{"scope_creep_risks":[],"missing_terms":[],"pricing_traps":[],"scam_flags":[],"risk_level":"low"}', '{"line_items":[{"description":"x","quantity":2,"unit_price":3,"total":0}],"currency":"USD","subtotal":0,"total":0,"terms":[],"reply_email":"ok"}', '{"passed":true,"issues_found":[],"rounds":0}'])
    monkeypatch.setattr("backend.app.agents._base.call_llm", lambda *a: next(replies))
    result = pipeline.run_pipeline("need x", "email")
    assert result.status == "pending_approval" and result.draft.total == 6

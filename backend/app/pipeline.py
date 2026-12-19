import uuid
from backend.app.agents import extractor, auditor, drafter, critic
from backend.app.schemas import RunResponse
def run_pipeline(text, source):
    ex = extractor.run(text); au = auditor.run(text, ex); dr = drafter.run(text, ex, au); cr = critic.run(text, ex, au, dr)
    rounds = 1
    while not cr.passed and rounds < 2:
        rounds += 1; dr = drafter.run(text, ex, au, cr.issues_found); cr = critic.run(text, ex, au, dr)
    cr.rounds = rounds
    return RunResponse(run_id=str(uuid.uuid4()), extractor=ex, auditor=au, draft=dr, critic=cr, status="pending_approval")

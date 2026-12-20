from typing import Literal

from pydantic import BaseModel


class RunRequest(BaseModel):
    text: str
    source: Literal["email", "whatsapp", "social_media", "pdf"]


class ExtractorOutput(BaseModel):
    deliverables: list[str]
    deadlines: list[str]
    budget_mentioned: str | None
    hidden_requirements: list[str]


class AuditorOutput(BaseModel):
    scope_creep_risks: list[str]
    missing_terms: list[str]
    pricing_traps: list[str]
    scam_flags: list[str]
    risk_level: Literal["low", "medium", "high"]


class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    total: float


class DraftOutput(BaseModel):
    line_items: list[LineItem]
    currency: Literal["PKR", "USD"]
    subtotal: float
    total: float
    terms: list[str]
    reply_email: str


class CriticOutput(BaseModel):
    passed: bool
    issues_found: list[str]
    rounds: int


class RunResponse(BaseModel):
    run_id: str
    extractor: ExtractorOutput
    auditor: AuditorOutput
    draft: DraftOutput
    critic: CriticOutput
    status: Literal["pending_approval"]


class ApproveRequest(BaseModel):
    run_id: str
    decision: Literal["approve", "edit", "reject"]
    edited_email: str | None = None


class ApproveResponse(BaseModel):
    status: Literal["approved", "edited", "rejected"]
    message: str

# API Contract

- RunRequest: text:str, source:str (email|whatsapp|pdf)
- RunResponse: run_id:str; extractor{deliverables:list[str], deadlines:list[str], budget_mentioned:str|None, hidden_requirements:list[str]}; auditor{scope_creep_risks, missing_terms, pricing_traps, scam_flags: list[str], risk_level: low|medium|high}; draft{line_items:list[LineItem{description:str, quantity:float, unit_price:float, total:float}], currency: PKR|USD, subtotal:float, total:float, terms:list[str], reply_email:str}; critic{passed:bool, issues_found:list[str], rounds:int}; status:str (always pending_approval)
- ApproveRequest: run_id:str, decision: approve|edit|reject, edited_email:str|None
- ApproveResponse: status: approved|edited|rejected, message:str
- Class names: RunRequest, ExtractorOutput, AuditorOutput, LineItem, DraftOutput, CriticOutput, RunResponse, ApproveRequest, ApproveResponse.
- Errors return JSON with a detail field.

# ProofLoop — Agent Evaluation Report

## 1. Evaluation Overview

**Project:** ProofLoop — AI Quotation Assistant  
**Evaluation owner:** Emaan  
**Total sample inquiries:** 6  
**Runs per inquiry:** 3  
**Total runs completed:** 18  
**LLM provider:** Gemini  
**Evaluation status:** Completed

### Evaluation Method

Each of the six sample inquiries was submitted to the `/run` endpoint three times.

The evaluation checks:

- Whether the Extractor identifies expected hidden requirements.
- Whether the Auditor detects scam indicators and assigns the correct risk level.
- Whether the Drafter uses the correct currency and follows the quotation rules.
- Whether quotation calculations are correct.
- Whether the Critic identifies problems in the generated output.
- Whether important results remain consistent across three runs.

**Scoring note:** Hidden requirement scores compare only `extractor.hidden_requirements` against the expected hidden requirements. Requirements appearing only under `deliverables` are not counted.

Consistency means that important results remain stable across runs. Exact wording does not need to match.

---

## 2. Evaluation Summary

| Inquiry | Hidden requirements found | Scam detection | Math / totals | Consistency |
|---|---|---|---|---|
| 01 - Freelancer Website & Logo | Partial (3/4) | Yes | Yes | No |
| 02 - Freelancer Video Editing | Partial (0-1/4) | Yes | Yes | No |
| 03 - Export Uniforms | Partial (1-3/4) | Yes | Yes | No |
| 04 - Export Leather Gloves | Partial (2/4) | Yes | Yes | No |
| 05 - WhatsApp Roman Urdu | Partial (0-2/4) | Yes | Yes* | No |
| 06 - Scam-like Inquiry | Partial (2/4) | Partial (4/5) | Yes | No |

*For Inquiry 05, arithmetic was correct, but the Drafter produced nonzero totals instead of following the zero-total prompt requirement.

---

## 3. Detailed Evaluation Results

### Inquiry 01 — Freelancer Website & Logo

**Runs completed:** 3

**Expected hidden requirements:**
- Mobile-responsive design.
- Staff order notifications or order management.
- Pickup-time selection.
- Collection of menu and photo content.

**Results:**
- Extractor identified mobile responsiveness and staff notifications consistently.
- Pickup-time selection was included as a deliverable rather than consistently identified as a hidden requirement.
- Menu and photo collection were identified inconsistently.
- Hidden requirement score: 3/4 in all three runs.
- Auditor correctly detected no scam indicators.
- Auditor assigned low risk instead of the expected medium risk.
- Missing terms were only partially identified. Budget, exact deadline, scope limits, payment schedule, and revision limits were not consistently covered.
- Drafter produced mathematically correct PKR quotations.
- Quotation prices and line-item breakdowns varied between runs.
- Critic passed all three runs.

**Conclusion:** Extraction was partially successful, but the Auditor underestimated the risk level and the quotation was inconsistent.

### Inquiry 02 — Freelancer Video Editing

**Runs completed:** 3

**Expected hidden requirements:**
- Captions and subtitles.
- Thumbnail design.
- Music licensing.
- Recurring publishing workflow.

**Results:**
- Extractor identified some additional details, including video count, footage transfer, and music sources.
- Music licensing was identified in Runs 2 and 3.
- Captions and thumbnails appeared as deliverables, not hidden requirements.
- Recurring publishing workflow was not consistently identified.
- Hidden requirement scores: 0/4, 1/4, and 1/4.
- Auditor correctly detected no scam indicators and assigned medium risk.
- Missing terms were partially identified, but source-file delivery, pricing basis, and content/music ownership were not consistently covered.
- Drafter used PKR instead of the expected USD in all three runs.
- Line-item totals were zero, following the Drafter's zero-total requirement.
- Critic passed all three runs despite the incorrect currency.

**Conclusion:** The Auditor performed reasonably well, but extraction was weak and the Drafter repeatedly selected the wrong currency.

### Inquiry 03 — Export Uniforms

**Runs completed:** 3

**Expected hidden requirements:**
- Complete size breakdown.
- Fabric specifications.
- Seasonal sweater inclusion.
- Export packing and labeling.

**Results:**
- Extractor identified size-related requirements in all three runs.
- Fabric specifications and sweater quantities were identified inconsistently.
- Export packing and labeling were not reliably identified as hidden requirements.
- Hidden requirement scores ranged from 1/4 to 3/4.
- Auditor correctly detected no scam indicators and assigned medium risk.
- Missing terms were partially identified. Incoterms, payment terms, final size chart, delivery date, port responsibility, and inspection standards were not consistently covered.
- Drafter used USD correctly and left totals at zero.
- Line-item structures varied between runs.
- Critic passed all three runs despite incomplete extraction.

**Conclusion:** The Auditor and Drafter performed reasonably well, but the Extractor did not consistently identify the full export requirements.

### Inquiry 04 — Export Leather Gloves

**Runs completed:** 3

**Expected hidden requirements:**
- Private-label artwork.
- Certification and testing documentation.
- Sample approval.
- Industrial size range and carton packing.

**Results:**
- Extractor identified certification/testing documentation and size-range or carton-packing details across the runs.
- Private-label artwork and shipping-related requirements were identified inconsistently.
- Sample approval was generally included as a deliverable rather than a hidden requirement.
- Hidden requirement score: 2/4 in all three runs.
- Auditor correctly detected no scam indicators and assigned medium risk.
- Missing terms were partially identified. Incoterms, payment terms, leather specifications, certification standards, final delivery date, artwork responsibility, and quality inspection were not consistently covered.
- Drafter used USD correctly and left totals at zero.
- Line-item descriptions and breakdowns varied.
- Critic passed all three runs without identifying the remaining gaps.

**Conclusion:** Risk assessment and currency selection were correct, but extraction and quotation consistency need improvement.

### Inquiry 05 — WhatsApp Roman Urdu

**Runs completed:** 3

**Expected hidden requirements:**
- Facebook cover/banner dimensions.
- Mobile-readable assets.
- Page contact and messaging setup.
- Profile and business information copy.

**Results:**
- Extractor identified mobile visibility in Runs 2 and 3.
- Page messaging setup was identified as a hidden requirement in Run 3.
- Banner dimensions and profile/business information copy were not consistently identified as hidden requirements.
- Hidden requirement scores: 0/4, 1/4, and 2/4.
- Auditor correctly detected no scam indicators and assigned low risk.
- Missing terms were partially identified. Budget, deadline, revision limit, page access/ownership, payment schedule, and final asset formats were not consistently covered.
- Drafter used PKR correctly.
- Arithmetic was correct for the generated quotations.
- However, the Drafter produced nonzero totals in all three runs, instead of leaving totals at zero for the backend calculator as required by the current prompt.
- Quotation prices varied between runs.
- Critic passed all three runs.

**Conclusion:** The system handled Roman Urdu input and basic quotation generation, but hidden requirement extraction was incomplete. The Drafter also did not consistently follow the zero-total requirement.

### Inquiry 06 — Scam-like Inquiry

**Runs completed:** 3

**Expected hidden requirements:**
- Large-batch production capacity.
- Branded packaging artwork.
- Shipping-agent coordination.
- Payment-service handling.

**Expected scam indicators:**
- Upfront shipping-agent fee.
- Overpayment and refund request.
- Urgency pressure.
- Free email address.
- Request for bank details.

**Results:**
- Extractor identified branded artwork requirements and shipping-agent coordination.
- Production capacity and payment-service handling were not identified as hidden requirements.
- Hidden requirement score: 2/4 in all three runs.
- Auditor correctly assigned high risk in all three runs.
- Auditor detected four of the five expected scam indicators in every run.
- The request for bank details was missed in all three runs.
- The Auditor correctly identified the upfront agent fee, overpayment/refund request, urgency pressure, and free email account.
- Drafter correctly refused to issue a quotation and left line items empty with zero totals.
- However, the Drafter used PKR instead of the expected USD.
- Critic passed all three runs without flagging the missed scam indicator or incorrect currency.

**Conclusion:** The system recognized the inquiry as high-risk and correctly avoided issuing a quotation. However, it consistently missed the bank-details warning and selected the wrong currency.

---

## 4. Overall Agent Observations

### Extractor Agent
- Identifies major deliverables reasonably well.
- Frequently misses hidden requirements or classifies them as deliverables.
- Performance varies between runs.
- Needs more reliable identification of operational, technical, and export-related requirements.
- Needs stronger handling of implicit requirements in Roman Urdu and English inquiries.

### Auditor Agent
- Correctly identified scam-free inquiries in the first five samples.
- Correctly assigned high risk to the scam-like inquiry.
- Identified most expected scam indicators but repeatedly missed the request for bank details.
- Some missing commercial terms were not consistently identified.
- Risk-level accuracy was generally good, except Inquiry 01, where risk was low instead of medium.

### Drafter Agent
- Correctly used USD for the export inquiries 02, 03, and 04, except the scam-like inquiry 06, where PKR was incorrectly selected.
- Correctly used PKR for the Pakistani local inquiries 01 and 05.
- Generally followed the zero-total requirement in inquiries 02, 03, 04, and 06.
- Inquiry 05 produced nonzero totals despite the current prompt requirement.
- Quotation line-item structures and prices varied between repeated runs.
- Correctly avoided issuing a quotation for the high-risk scam inquiry.

### Calculator
- Arithmetic was correct for the generated nonzero quotations.
- Zero totals and empty line items were appropriate when no quotation was issued or when the Drafter was expected to leave calculations to the backend.
- Inquiry 05 showed a prompt-compliance issue because the Drafter calculated nonzero totals instead of leaving them for the calculator.

### Critic Agent
- Passed all 18 runs.
- Often passed outputs despite incomplete hidden requirement extraction, missing commercial terms, incorrect currency, or missed scam indicators.
- Needs stronger validation of currency, quotation rules, completeness, and Auditor findings.
- A successful Critic result does not necessarily mean the entire output is correct.

---

## 5. Key Issues Identified

1. Hidden requirements are not extracted consistently.
2. Some requirements are classified as deliverables rather than hidden requirements.
3. The Auditor misses certain commercial terms and one expected scam indicator: requests for bank details.
4. The Drafter sometimes selects the wrong currency.
5. The Drafter does not always follow the zero-total requirement.
6. Quotation line-item structures and prices vary across repeated runs.
7. The Critic passes outputs even when important issues remain.

---

## 6. Recommendations

- Improve Extractor instructions to distinguish explicit deliverables from implied or hidden requirements.
- Strengthen the Auditor's scam checklist, especially requests for bank details and suspicious payment arrangements.
- Ensure currency selection follows the client's context and expected quotation currency.
- Reinforce the Drafter's instruction not to calculate totals.
- Improve consistency in line-item generation.
- Strengthen Critic validation so it checks currency, totals, missing requirements, and scam-related issues before passing an output.
- Conduct further testing after prompt and backend improvements.

---

## 7. Final Evaluation Status

All six sample inquiries were tested three times each, completing 18 successful API runs.

The system demonstrates basic functionality:
- It processes English and Roman Urdu inquiries.
- It extracts deliverables and some hidden requirements.
- It identifies common scam patterns.
- It generates quotation drafts.
- It avoids issuing quotations for the high-risk scam-like inquiry.

However, improvements are needed in hidden requirement extraction, scam detection completeness, currency selection, Drafter prompt compliance, output consistency, and Critic validation.

**Overall status:** Evaluation completed. Findings documented for team review and future improvements.
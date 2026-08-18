---
document_id: SOP-009
type: policy
category: governance
risk_level: critical
tags: [model-risk, human-in-the-loop, ai-governance, guardrails]
owner: Model Risk Management
effective_date: 2026-01-05
related_sop_ids: [SOP-007]
---

# SOP-009: Model Risk & Human-in-the-Loop Review Policy

## Purpose

Governs the use of the FinGuard AI fraud detection model and its RAG
investigation copilot within fraud operations, and defines the boundaries
of what these tools may and may not do autonomously.

## Scope

Applies to the tabular fraud-risk model (Phase 2), its explanation output
(Phase 3), and the retrieval-augmented investigation assistant (Phase 4
onward) used by fraud analysts.

## Core Principle: Tools Assist, Analysts Decide

The fraud risk model and the investigation copilot are decision-support
tools, not decision-makers. Neither may independently determine that a
customer committed fraud, close a case, or take an irreversible action
(card block, transfer reversal, SAR filing) without a human analyst's
review and sign-off. This principle exists because:

- The model's predicted probability is not a calibrated likelihood of
  fraud (see the Phase 3 explanation report's calibration caveat) --
  treating a raw score as ground truth would misrepresent its actual meaning.
- Fraud determination frequently depends on context outside the model's
  features entirely: travel notifications, prior customer statements,
  regulatory constraints -- exactly the kind of institutional knowledge
  this document set exists to supply to a human, not to an automated decision.
- An incorrect autonomous fraud determination carries direct regulatory
  and customer-harm consequences (see SOP-005, SOP-008) that require
  human accountability.

## Requirements for the Investigation Copilot

1. **Grounded responses only.** Every substantive claim the copilot makes
   about SOPs or precedent must cite the specific document ID and section
   it was retrieved from. A response that cannot be traced to a specific
   retrieved passage must not be presented as a factual claim.
2. **Mandatory abstention.** When the retrieved case/policy context does
   not contain enough information to answer a question, the copilot must
   say so explicitly ("Insufficient information found in available
   policies") rather than generating a plausible-sounding but unsupported
   answer. An analyst acting on a fabricated citation is a worse outcome
   than an analyst told the system doesn't know.
3. **No autonomous fraud declarations.** The copilot may summarize
   evidence, surface similar precedent cases, and quote applicable SOP
   procedure. It may not output a statement asserting a specific customer
   committed fraud; that determination is reserved for the analyst
   following the relevant investigation SOP.
4. **Every recommendation is advisory.** Language like "based on SOP-002
   and case CASE-2026-0031, this pattern is consistent with account
   takeover" is appropriate. Language like "this is confirmed fraud" is not.

## Model Monitoring

The fraud risk model's precision/recall and the copilot's retrieval
quality (hit rate, groundedness, abstention accuracy -- see the Phase 11
evaluation framework) must be reviewed on a recurring basis by Model Risk
Management, independent of Fraud Operations, to detect drift or
degradation before it affects case outcomes.

## Related SOPs

SOP-007 (escalation matrix -- automated tooling never bypasses these
human escalation requirements).

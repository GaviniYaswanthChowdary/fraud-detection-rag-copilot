---
document_id: SOP-007
type: policy
category: escalation
risk_level: high
tags: [escalation, sla, severity-tiers]
owner: Fraud Operations
effective_date: 2026-01-05
related_sop_ids: [SOP-001, SOP-002, SOP-003]
---

# SOP-007: Fraud Alert Escalation Matrix & SLAs

## Purpose

Defines severity tiers, response-time SLAs, and escalation paths for
fraud alerts across all categories, so that analysts and their leads have
a consistent standard independent of which SOP generated the alert.

## Severity Tiers

| Tier | Criteria | Initial response SLA | Escalation |
|---|---|---|---|
| **Tier 1 — Critical** | Confirmed or highly likely account takeover; outbound transfer in progress; amount exceeds $5,000 | 15 minutes | Immediate transfer hold + team lead notification |
| **Tier 2 — High** | CNP fraud, travel fraud, or velocity burst with settled transactions; amount $500–$5,000 | 1 business hour | Analyst-owned; lead review if unresolved after 4 hours |
| **Tier 3 — Medium** | CNP or travel alerts under $500; velocity bursts fully blocked pre-settlement | 4 business hours | Analyst-owned |
| **Tier 4 — Low** | Travel false positives with corroborating itinerary evidence; low-risk pattern deviations | 1 business day | Auto-close eligible if travel notification exists |

## General Escalation Rules

- Any alert that cannot reach a resolution within its tier's SLA must be
  escalated to a team lead with a documented reason (customer
  unreachable, evidence inconclusive, cross-account pattern suspected).
- Any alert touching more than one account with similar characteristics
  within a 24-hour window (same merchant, same device fingerprint, same
  IP range) must be escalated regardless of individual transaction
  amount -- this is a signal of a coordinated attack, not an isolated incident.
- Tier 1 alerts must never wait for the standard queue; they page the
  on-call fraud lead directly.

## Team Lead Escalation Triggers

A team lead should be looped in, regardless of tier, when:

- The customer disputes the analyst's determination after it has been communicated.
- The case involves a regulatory reporting threshold (see SOP-008).
- The evidence is genuinely ambiguous after following the relevant SOP's procedure in full.
- The same account has three or more alerts within a rolling 30-day window.

## Relationship to Automated Model Scoring

The fraud detection model's predicted risk score and the cost-optimized
decision threshold (see the ML evaluation report) determine *whether* an
alert is generated, not which severity tier it receives once generated.
Tier assignment always follows the criteria in this table, based on the
alert category and dollar amount, not the model's raw probability score.

## Related SOPs

All investigation SOPs (001-004) reference this document for SLA timing.

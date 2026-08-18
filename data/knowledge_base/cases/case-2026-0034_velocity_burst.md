---
document_id: CASE-2026-0034
type: case
category: velocity_burst
risk_level: high
outcome: fraud_prevented
date_reported: '2026-02-13'
amount_usd: 171.34
merchant_category: gift_cards
customer_region: Albuquerque, NM
transaction_region: multiple online endpoints
analyst: J. Alvarez
related_sop_ids:
- SOP-003
- SOP-007
tags:
- velocity-burst
- card-testing
- gift-cards
---

# CASE-2026-0034: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $171.34 was submitted against the account in a short window at GiftHub Instant Codes (43 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-13 |
| Amount (USD) | $171.34 |
| Merchant / channel | GiftHub Instant Codes (43 attempts in <1hr) |
| Customer region | Albuquerque, NM |
| Transaction region | multiple online endpoints |
| Assigned analyst | J. Alvarez |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

J. Alvarez identified the pattern as consistent with automated card testing: many small-value authorizations submitted in rapid succession, most declined, with the few approved authorizations immediately followed by a larger purchase attempt.

## Resolution

The card was auto-blocked per SOP-003 after the velocity threshold was exceeded. No further authorizations were approved. A replacement card was issued and the cardholder was notified proactively.

## Outcome

**Fraud Prevented** (risk level: high)

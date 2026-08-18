---
document_id: CASE-2026-0031
type: case
category: velocity_burst
risk_level: high
outcome: fraud_prevented
date_reported: '2026-03-18'
amount_usd: 909.69
merchant_category: gift_cards
customer_region: Spokane, WA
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

# CASE-2026-0031: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $909.69 was submitted against the account in a short window at GiftHub Instant Codes (35 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-18 |
| Amount (USD) | $909.69 |
| Merchant / channel | GiftHub Instant Codes (35 attempts in <1hr) |
| Customer region | Spokane, WA |
| Transaction region | multiple online endpoints |
| Assigned analyst | J. Alvarez |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

Velocity thresholds configured for this merchant category triggered an automatic soft block after the transaction count exceeded the SOP-003 threshold within a rolling one-hour window. J. Alvarez reviewed the block before it was upheld.

## Resolution

The card was auto-blocked per SOP-003 after the velocity threshold was exceeded. No further authorizations were approved. A replacement card was issued and the cardholder was notified proactively.

## Outcome

**Fraud Prevented** (risk level: high)

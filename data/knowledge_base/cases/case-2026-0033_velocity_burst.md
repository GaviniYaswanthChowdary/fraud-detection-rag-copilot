---
document_id: CASE-2026-0033
type: case
category: velocity_burst
risk_level: high
outcome: fraud_prevented
date_reported: '2026-02-18'
amount_usd: 932.08
merchant_category: gift_cards
customer_region: Boise, ID
transaction_region: multiple online endpoints
analyst: A. Reyes
related_sop_ids:
- SOP-003
- SOP-007
tags:
- velocity-burst
- card-testing
- gift-cards
---

# CASE-2026-0033: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $932.08 was submitted against the account in a short window at QuickCard Rewards (36 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-18 |
| Amount (USD) | $932.08 |
| Merchant / channel | QuickCard Rewards (36 attempts in <1hr) |
| Customer region | Boise, ID |
| Transaction region | multiple online endpoints |
| Assigned analyst | A. Reyes |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

A. Reyes identified the pattern as consistent with automated card testing: many small-value authorizations submitted in rapid succession, most declined, with the few approved authorizations immediately followed by a larger purchase attempt.

## Resolution

The card was auto-blocked per SOP-003 after the velocity threshold was exceeded. No further authorizations were approved. A replacement card was issued and the cardholder was notified proactively.

## Outcome

**Fraud Prevented** (risk level: high)

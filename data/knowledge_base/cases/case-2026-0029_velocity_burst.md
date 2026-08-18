---
document_id: CASE-2026-0029
type: case
category: velocity_burst
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-04-07'
amount_usd: 180.51
merchant_category: gift_cards
customer_region: Tucson, AZ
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

# CASE-2026-0029: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $180.51 was submitted against the account in a short window at GiftHub Instant Codes (12 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-07 |
| Amount (USD) | $180.51 |
| Merchant / channel | GiftHub Instant Codes (12 attempts in <1hr) |
| Customer region | Tucson, AZ |
| Transaction region | multiple online endpoints |
| Assigned analyst | A. Reyes |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

A. Reyes identified the pattern as consistent with automated card testing: many small-value authorizations submitted in rapid succession, most declined, with the few approved authorizations immediately followed by a larger purchase attempt.

## Resolution

Several authorizations in the burst settled before the velocity block engaged. The cardholder confirmed none of the transactions were authorized. Settled transactions were submitted for reversal per SOP-003, and the card was reissued.

## Outcome

**Confirmed Fraud** (risk level: high)

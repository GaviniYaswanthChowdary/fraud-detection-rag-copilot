---
document_id: CASE-2026-0032
type: case
category: velocity_burst
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-02-08'
amount_usd: 346.57
merchant_category: online_retail
customer_region: Madison, WI
transaction_region: multiple online endpoints
analyst: M. Chen
related_sop_ids:
- SOP-003
- SOP-007
tags:
- velocity-burst
- card-testing
- online-retail
---

# CASE-2026-0032: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $346.57 was submitted against the account in a short window at ShopFast Direct (14 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-08 |
| Amount (USD) | $346.57 |
| Merchant / channel | ShopFast Direct (14 attempts in <1hr) |
| Customer region | Madison, WI |
| Transaction region | multiple online endpoints |
| Assigned analyst | M. Chen |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

M. Chen identified the pattern as consistent with automated card testing: many small-value authorizations submitted in rapid succession, most declined, with the few approved authorizations immediately followed by a larger purchase attempt.

## Resolution

Several authorizations in the burst settled before the velocity block engaged. The cardholder confirmed none of the transactions were authorized. Settled transactions were submitted for reversal per SOP-003, and the card was reissued.

## Outcome

**Confirmed Fraud** (risk level: high)

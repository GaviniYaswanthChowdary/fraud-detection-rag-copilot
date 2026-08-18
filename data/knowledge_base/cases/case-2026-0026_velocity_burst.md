---
document_id: CASE-2026-0026
type: case
category: velocity_burst
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-05-03'
amount_usd: 387.83
merchant_category: online_retail
customer_region: Tucson, AZ
transaction_region: multiple online endpoints
analyst: T. Whitfield
related_sop_ids:
- SOP-003
- SOP-007
tags:
- velocity-burst
- card-testing
- online-retail
---

# CASE-2026-0026: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $387.83 was submitted against the account in a short window at MegaMart Online (20 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-03 |
| Amount (USD) | $387.83 |
| Merchant / channel | MegaMart Online (20 attempts in <1hr) |
| Customer region | Tucson, AZ |
| Transaction region | multiple online endpoints |
| Assigned analyst | T. Whitfield |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

T. Whitfield observed the transaction amounts increasing incrementally across the burst, consistent with an automated script probing the account's available balance and per-transaction limits before attempting a maximum-value withdrawal.

## Resolution

Several authorizations in the burst settled before the velocity block engaged. The cardholder confirmed none of the transactions were authorized. Settled transactions were submitted for reversal per SOP-003, and the card was reissued.

## Outcome

**Confirmed Fraud** (risk level: high)

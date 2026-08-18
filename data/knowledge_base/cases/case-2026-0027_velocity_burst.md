---
document_id: CASE-2026-0027
type: case
category: velocity_burst
risk_level: high
outcome: fraud_prevented
date_reported: '2026-03-01'
amount_usd: 109.88
merchant_category: online_retail
customer_region: Columbus, OH
transaction_region: multiple online endpoints
analyst: N. Haddad
related_sop_ids:
- SOP-003
- SOP-007
tags:
- velocity-burst
- card-testing
- online-retail
---

# CASE-2026-0027: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $109.88 was submitted against the account in a short window at MegaMart Online (23 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-01 |
| Amount (USD) | $109.88 |
| Merchant / channel | MegaMart Online (23 attempts in <1hr) |
| Customer region | Columbus, OH |
| Transaction region | multiple online endpoints |
| Assigned analyst | N. Haddad |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

Velocity thresholds configured for this merchant category triggered an automatic soft block after the transaction count exceeded the SOP-003 threshold within a rolling one-hour window. N. Haddad reviewed the block before it was upheld.

## Resolution

The card was auto-blocked per SOP-003 after the velocity threshold was exceeded. No further authorizations were approved. A replacement card was issued and the cardholder was notified proactively.

## Outcome

**Fraud Prevented** (risk level: high)

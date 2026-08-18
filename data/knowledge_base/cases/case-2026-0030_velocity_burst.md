---
document_id: CASE-2026-0030
type: case
category: velocity_burst
risk_level: high
outcome: fraud_prevented
date_reported: '2026-04-15'
amount_usd: 1271.05
merchant_category: online_retail
customer_region: Spokane, WA
transaction_region: multiple online endpoints
analyst: D. Kowalski
related_sop_ids:
- SOP-003
- SOP-007
tags:
- velocity-burst
- card-testing
- online-retail
---

# CASE-2026-0030: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $1,271.05 was submitted against the account in a short window at MegaMart Online (44 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-15 |
| Amount (USD) | $1,271.05 |
| Merchant / channel | MegaMart Online (44 attempts in <1hr) |
| Customer region | Spokane, WA |
| Transaction region | multiple online endpoints |
| Assigned analyst | D. Kowalski |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

D. Kowalski identified the pattern as consistent with automated card testing: many small-value authorizations submitted in rapid succession, most declined, with the few approved authorizations immediately followed by a larger purchase attempt.

## Resolution

The card was auto-blocked per SOP-003 after the velocity threshold was exceeded. No further authorizations were approved. A replacement card was issued and the cardholder was notified proactively.

## Outcome

**Fraud Prevented** (risk level: high)

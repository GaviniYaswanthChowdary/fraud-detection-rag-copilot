---
document_id: CASE-2026-0025
type: case
category: velocity_burst
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-03-06'
amount_usd: 578.39
merchant_category: crypto_exchange
customer_region: Portland, ME
transaction_region: multiple online endpoints
analyst: D. Kowalski
related_sop_ids:
- SOP-003
- SOP-007
tags:
- velocity-burst
- card-testing
- crypto-exchange
---

# CASE-2026-0025: Velocity Burst / Card Testing

## Summary

A burst of transactions totaling $578.39 was submitted against the account in a short window at NovaChain Digital Assets (18 attempts in <1hr). Transactions originated from multiple online endpoints.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-06 |
| Amount (USD) | $578.39 |
| Merchant / channel | NovaChain Digital Assets (18 attempts in <1hr) |
| Customer region | Portland, ME |
| Transaction region | multiple online endpoints |
| Assigned analyst | D. Kowalski |
| Related SOPs | SOP-003, SOP-007 |

## Investigation Notes

D. Kowalski identified the pattern as consistent with automated card testing: many small-value authorizations submitted in rapid succession, most declined, with the few approved authorizations immediately followed by a larger purchase attempt.

## Resolution

Several authorizations in the burst settled before the velocity block engaged. The cardholder confirmed none of the transactions were authorized. Settled transactions were submitted for reversal per SOP-003, and the card was reissued.

## Outcome

**Confirmed Fraud** (risk level: high)

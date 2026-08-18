---
document_id: CASE-2026-0040
type: case
category: travel_fraud
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-02-24'
amount_usd: 405.56
merchant_category: in_person_pos
customer_region: Sacramento, CA
transaction_region: Jakarta, Indonesia (~15,200 km from home address)
analyst: S. Patel
related_sop_ids:
- SOP-004
- SOP-005
- SOP-007
tags:
- travel-fraud
- impossible-travel
- international
---

# CASE-2026-0040: Cross-Border Travel Fraud

## Summary

A transaction of $405.56 was authorized at point-of-sale terminal, Jakarta, Indonesia, in Jakarta, Indonesia (~15,200 km from home address). The cardholder's home address and prior transaction history are both based in Sacramento, CA, with no travel notification on file.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-24 |
| Amount (USD) | $405.56 |
| Merchant / channel | point-of-sale terminal, Jakarta, Indonesia |
| Customer region | Sacramento, CA |
| Transaction region | Jakarta, Indonesia (~15,200 km from home address) |
| Assigned analyst | S. Patel |
| Related SOPs | SOP-004, SOP-005, SOP-007 |

## Investigation Notes

S. Patel confirmed no travel notification, no recent card-present transaction along a plausible travel route, and no prior account history in the region -- three independent signals consistent with a cloned or stolen physical card used abroad.

## Resolution

The cardholder confirmed the card never left their possession and had not traveled. The card was blocked immediately and the transaction reversed per SOP-004 and SOP-005.

## Outcome

**Confirmed Fraud** (risk level: critical)

---
document_id: CASE-2026-0036
type: case
category: travel_fraud
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-03-22'
amount_usd: 995.61
merchant_category: in_person_pos
customer_region: Spokane, WA
transaction_region: Bucharest, Romania (~7,900 km from home address)
analyst: R. Novak
related_sop_ids:
- SOP-004
- SOP-005
- SOP-007
tags:
- travel-fraud
- impossible-travel
- international
---

# CASE-2026-0036: Cross-Border Travel Fraud

## Summary

A transaction of $995.61 was authorized at point-of-sale terminal, Bucharest, Romania, in Bucharest, Romania (~7,900 km from home address). The cardholder's home address and prior transaction history are both based in Spokane, WA, with no travel notification on file.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-22 |
| Amount (USD) | $995.61 |
| Merchant / channel | point-of-sale terminal, Bucharest, Romania |
| Customer region | Spokane, WA |
| Transaction region | Bucharest, Romania (~7,900 km from home address) |
| Assigned analyst | R. Novak |
| Related SOPs | SOP-004, SOP-005, SOP-007 |

## Investigation Notes

R. Novak confirmed no travel notification, no recent card-present transaction along a plausible travel route, and no prior account history in the region -- three independent signals consistent with a cloned or stolen physical card used abroad.

## Resolution

The cardholder confirmed the card never left their possession and had not traveled. The card was blocked immediately and the transaction reversed per SOP-004 and SOP-005.

## Outcome

**Confirmed Fraud** (risk level: critical)

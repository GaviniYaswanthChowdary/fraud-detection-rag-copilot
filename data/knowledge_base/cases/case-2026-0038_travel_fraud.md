---
document_id: CASE-2026-0038
type: case
category: travel_fraud
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-02-08'
amount_usd: 1937.54
merchant_category: in_person_pos
customer_region: Albuquerque, NM
transaction_region: Lagos, Nigeria (~9,400 km from home address)
analyst: J. Alvarez
related_sop_ids:
- SOP-004
- SOP-005
- SOP-007
tags:
- travel-fraud
- impossible-travel
- international
---

# CASE-2026-0038: Cross-Border Travel Fraud

## Summary

A transaction of $1,937.54 was authorized at point-of-sale terminal, Lagos, Nigeria, in Lagos, Nigeria (~9,400 km from home address). The cardholder's home address and prior transaction history are both based in Albuquerque, NM, with no travel notification on file.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-08 |
| Amount (USD) | $1,937.54 |
| Merchant / channel | point-of-sale terminal, Lagos, Nigeria |
| Customer region | Albuquerque, NM |
| Transaction region | Lagos, Nigeria (~9,400 km from home address) |
| Assigned analyst | J. Alvarez |
| Related SOPs | SOP-004, SOP-005, SOP-007 |

## Investigation Notes

J. Alvarez confirmed no travel notification, no recent card-present transaction along a plausible travel route, and no prior account history in the region -- three independent signals consistent with a cloned or stolen physical card used abroad.

## Resolution

The cardholder confirmed the card never left their possession and had not traveled. The card was blocked immediately and the transaction reversed per SOP-004 and SOP-005.

## Outcome

**Confirmed Fraud** (risk level: critical)

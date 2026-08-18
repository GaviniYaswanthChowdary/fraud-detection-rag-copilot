---
document_id: CASE-2026-0035
type: case
category: travel_fraud
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-04-04'
amount_usd: 1644.08
merchant_category: in_person_pos
customer_region: Chattanooga, TN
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

# CASE-2026-0035: Cross-Border Travel Fraud

## Summary

A transaction of $1,644.08 was authorized at point-of-sale terminal, Lagos, Nigeria, in Lagos, Nigeria (~9,400 km from home address). The cardholder's home address and prior transaction history are both based in Chattanooga, TN, with no travel notification on file.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-04 |
| Amount (USD) | $1,644.08 |
| Merchant / channel | point-of-sale terminal, Lagos, Nigeria |
| Customer region | Chattanooga, TN |
| Transaction region | Lagos, Nigeria (~9,400 km from home address) |
| Assigned analyst | J. Alvarez |
| Related SOPs | SOP-004, SOP-005, SOP-007 |

## Investigation Notes

J. Alvarez calculated that the time elapsed since the cardholder's previous transaction was insufficient for physical travel to the authorization location, meeting the SOP-004 'impossible travel' criteria.

## Resolution

The cardholder confirmed the card never left their possession and had not traveled. The card was blocked immediately and the transaction reversed per SOP-004 and SOP-005.

## Outcome

**Confirmed Fraud** (risk level: critical)

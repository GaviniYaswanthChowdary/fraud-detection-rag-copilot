---
document_id: CASE-2026-0041
type: case
category: travel_fraud
risk_level: high
outcome: chargeback_denied
date_reported: '2026-04-14'
amount_usd: 938.65
merchant_category: in_person_pos
customer_region: Portland, ME
transaction_region: Kyiv, Ukraine (~8,200 km from home address)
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

# CASE-2026-0041: Cross-Border Travel Fraud

## Summary

A transaction of $938.65 was authorized at point-of-sale terminal, Kyiv, Ukraine, in Kyiv, Ukraine (~8,200 km from home address). The cardholder's home address and prior transaction history are both based in Portland, ME, with no travel notification on file.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-14 |
| Amount (USD) | $938.65 |
| Merchant / channel | point-of-sale terminal, Kyiv, Ukraine |
| Customer region | Portland, ME |
| Transaction region | Kyiv, Ukraine (~8,200 km from home address) |
| Assigned analyst | J. Alvarez |
| Related SOPs | SOP-004, SOP-005, SOP-007 |

## Investigation Notes

J. Alvarez calculated that the time elapsed since the cardholder's previous transaction was insufficient for physical travel to the authorization location, meeting the SOP-004 'impossible travel' criteria.

## Resolution

Investigation found the cardholder had, in fact, traveled to the region shortly before the transaction but had not updated their travel notification. Card-present chip verification at the point of sale matched the physical card. The dispute was denied.

## Outcome

**Chargeback Denied** (risk level: high)

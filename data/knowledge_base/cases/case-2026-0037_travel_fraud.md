---
document_id: CASE-2026-0037
type: case
category: travel_fraud
risk_level: high
outcome: chargeback_denied
date_reported: '2026-05-12'
amount_usd: 1867.3
merchant_category: in_person_pos
customer_region: Richmond, VA
transaction_region: Ho Chi Minh City, Vietnam (~13,600 km from home address)
analyst: A. Reyes
related_sop_ids:
- SOP-004
- SOP-005
- SOP-007
tags:
- travel-fraud
- impossible-travel
- international
---

# CASE-2026-0037: Cross-Border Travel Fraud

## Summary

A transaction of $1,867.30 was authorized at point-of-sale terminal, Ho Chi Minh City, Vietnam, in Ho Chi Minh City, Vietnam (~13,600 km from home address). The cardholder's home address and prior transaction history are both based in Richmond, VA, with no travel notification on file.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-12 |
| Amount (USD) | $1,867.30 |
| Merchant / channel | point-of-sale terminal, Ho Chi Minh City, Vietnam |
| Customer region | Richmond, VA |
| Transaction region | Ho Chi Minh City, Vietnam (~13,600 km from home address) |
| Assigned analyst | A. Reyes |
| Related SOPs | SOP-004, SOP-005, SOP-007 |

## Investigation Notes

A. Reyes calculated that the time elapsed since the cardholder's previous transaction was insufficient for physical travel to the authorization location, meeting the SOP-004 'impossible travel' criteria.

## Resolution

Investigation found the cardholder had, in fact, traveled to the region shortly before the transaction but had not updated their travel notification. Card-present chip verification at the point of sale matched the physical card. The dispute was denied.

## Outcome

**Chargeback Denied** (risk level: high)

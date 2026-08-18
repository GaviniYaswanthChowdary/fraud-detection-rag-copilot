---
document_id: CASE-2026-0039
type: case
category: travel_fraud
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-04-03'
amount_usd: 1708.55
merchant_category: in_person_pos
customer_region: Albuquerque, NM
transaction_region: Kyiv, Ukraine (~8,200 km from home address)
analyst: K. Okafor
related_sop_ids:
- SOP-004
- SOP-005
- SOP-007
tags:
- travel-fraud
- impossible-travel
- international
---

# CASE-2026-0039: Cross-Border Travel Fraud

## Summary

A transaction of $1,708.55 was authorized at point-of-sale terminal, Kyiv, Ukraine, in Kyiv, Ukraine (~8,200 km from home address). The cardholder's home address and prior transaction history are both based in Albuquerque, NM, with no travel notification on file.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-03 |
| Amount (USD) | $1,708.55 |
| Merchant / channel | point-of-sale terminal, Kyiv, Ukraine |
| Customer region | Albuquerque, NM |
| Transaction region | Kyiv, Ukraine (~8,200 km from home address) |
| Assigned analyst | K. Okafor |
| Related SOPs | SOP-004, SOP-005, SOP-007 |

## Investigation Notes

K. Okafor calculated that the time elapsed since the cardholder's previous transaction was insufficient for physical travel to the authorization location, meeting the SOP-004 'impossible travel' criteria.

## Resolution

The cardholder confirmed the card never left their possession and had not traveled. The card was blocked immediately and the transaction reversed per SOP-004 and SOP-005.

## Outcome

**Confirmed Fraud** (risk level: critical)

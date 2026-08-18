---
document_id: CASE-2026-0048
type: case
category: travel_false_positive
risk_level: low
outcome: false_positive
date_reported: '2026-02-14'
amount_usd: 683.63
merchant_category: in_person_pos
customer_region: Tampa, FL
transaction_region: Vancouver, Canada (~2,400 km from home address)
analyst: R. Novak
related_sop_ids:
- SOP-004
- SOP-006
tags:
- travel-false-positive
- legitimate-travel
- international
---

# CASE-2026-0048: Travel-Related False Positive

## Summary

A transaction of $683.63 was authorized at hotel or restaurant POS, Vancouver, Canada, in Vancouver, Canada (~2,400 km from home address), and was automatically flagged for review due to the distance from the cardholder's home address in Tampa, FL.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-14 |
| Amount (USD) | $683.63 |
| Merchant / channel | hotel or restaurant POS, Vancouver, Canada |
| Customer region | Tampa, FL |
| Transaction region | Vancouver, Canada (~2,400 km from home address) |
| Assigned analyst | R. Novak |
| Related SOPs | SOP-004, SOP-006 |

## Investigation Notes

The transaction was preceded by an airline purchase and a hotel pre-authorization on the same card several days earlier, forming a plausible travel itinerary. R. Novak treated this transaction history as sufficient context without requiring direct customer contact.

## Resolution

The alert was closed as a false positive per SOP-004. No card action was taken. The account was flagged with a temporary travel context so similar transactions in the same region over the following two weeks bypass the distance-based rule.

## Outcome

**False Positive** (risk level: low)

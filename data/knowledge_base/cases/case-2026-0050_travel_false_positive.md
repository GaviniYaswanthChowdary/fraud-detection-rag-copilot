---
document_id: CASE-2026-0050
type: case
category: travel_false_positive
risk_level: low
outcome: false_positive
date_reported: '2026-05-28'
amount_usd: 770.73
merchant_category: in_person_pos
customer_region: Sacramento, CA
transaction_region: Barcelona, Spain (~5,900 km from home address)
analyst: D. Kowalski
related_sop_ids:
- SOP-004
- SOP-006
tags:
- travel-false-positive
- legitimate-travel
- international
---

# CASE-2026-0050: Travel-Related False Positive

## Summary

A transaction of $770.73 was authorized at hotel or restaurant POS, Barcelona, Spain, in Barcelona, Spain (~5,900 km from home address), and was automatically flagged for review due to the distance from the cardholder's home address in Sacramento, CA.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-28 |
| Amount (USD) | $770.73 |
| Merchant / channel | hotel or restaurant POS, Barcelona, Spain |
| Customer region | Sacramento, CA |
| Transaction region | Barcelona, Spain (~5,900 km from home address) |
| Assigned analyst | D. Kowalski |
| Related SOPs | SOP-004, SOP-006 |

## Investigation Notes

The transaction was preceded by an airline purchase and a hotel pre-authorization on the same card several days earlier, forming a plausible travel itinerary. D. Kowalski treated this transaction history as sufficient context without requiring direct customer contact.

## Resolution

The alert was closed as a false positive per SOP-004. No card action was taken. The account was flagged with a temporary travel context so similar transactions in the same region over the following two weeks bypass the distance-based rule.

## Outcome

**False Positive** (risk level: low)

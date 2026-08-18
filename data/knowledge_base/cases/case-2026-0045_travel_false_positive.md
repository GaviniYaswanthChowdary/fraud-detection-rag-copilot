---
document_id: CASE-2026-0045
type: case
category: travel_false_positive
risk_level: low
outcome: false_positive
date_reported: '2026-02-17'
amount_usd: 843.94
merchant_category: in_person_pos
customer_region: Sacramento, CA
transaction_region: "Canc\xFAn, Mexico (~1,900 km from home address)"
analyst: S. Patel
related_sop_ids:
- SOP-004
- SOP-006
tags:
- travel-false-positive
- legitimate-travel
- international
---

# CASE-2026-0045: Travel-Related False Positive

## Summary

A transaction of $843.94 was authorized at hotel or restaurant POS, Cancún, Mexico, in Cancún, Mexico (~1,900 km from home address), and was automatically flagged for review due to the distance from the cardholder's home address in Sacramento, CA.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-17 |
| Amount (USD) | $843.94 |
| Merchant / channel | hotel or restaurant POS, Cancún, Mexico |
| Customer region | Sacramento, CA |
| Transaction region | Cancún, Mexico (~1,900 km from home address) |
| Assigned analyst | S. Patel |
| Related SOPs | SOP-004, SOP-006 |

## Investigation Notes

The transaction was preceded by an airline purchase and a hotel pre-authorization on the same card several days earlier, forming a plausible travel itinerary. S. Patel treated this transaction history as sufficient context without requiring direct customer contact.

## Resolution

The alert was closed as a false positive per SOP-004. No card action was taken. The account was flagged with a temporary travel context so similar transactions in the same region over the following two weeks bypass the distance-based rule.

## Outcome

**False Positive** (risk level: low)

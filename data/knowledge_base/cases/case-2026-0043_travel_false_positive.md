---
document_id: CASE-2026-0043
type: case
category: travel_false_positive
risk_level: low
outcome: false_positive
date_reported: '2026-02-17'
amount_usd: 624.22
merchant_category: in_person_pos
customer_region: Boise, ID
transaction_region: "Canc\xFAn, Mexico (~1,900 km from home address)"
analyst: A. Reyes
related_sop_ids:
- SOP-004
- SOP-006
tags:
- travel-false-positive
- legitimate-travel
- international
---

# CASE-2026-0043: Travel-Related False Positive

## Summary

A transaction of $624.22 was authorized at hotel or restaurant POS, Cancún, Mexico, in Cancún, Mexico (~1,900 km from home address), and was automatically flagged for review due to the distance from the cardholder's home address in Boise, ID.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-17 |
| Amount (USD) | $624.22 |
| Merchant / channel | hotel or restaurant POS, Cancún, Mexico |
| Customer region | Boise, ID |
| Transaction region | Cancún, Mexico (~1,900 km from home address) |
| Assigned analyst | A. Reyes |
| Related SOPs | SOP-004, SOP-006 |

## Investigation Notes

The transaction was preceded by an airline purchase and a hotel pre-authorization on the same card several days earlier, forming a plausible travel itinerary. A. Reyes treated this transaction history as sufficient context without requiring direct customer contact.

## Resolution

The alert was closed as a false positive per SOP-004. No card action was taken. The account was flagged with a temporary travel context so similar transactions in the same region over the following two weeks bypass the distance-based rule.

## Outcome

**False Positive** (risk level: low)

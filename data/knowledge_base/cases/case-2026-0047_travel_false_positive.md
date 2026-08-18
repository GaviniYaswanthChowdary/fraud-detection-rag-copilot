---
document_id: CASE-2026-0047
type: case
category: travel_false_positive
risk_level: low
outcome: false_positive
date_reported: '2026-05-16'
amount_usd: 525.87
merchant_category: in_person_pos
customer_region: Tucson, AZ
transaction_region: Auckland, New Zealand (~8,200 km from home address)
analyst: M. Chen
related_sop_ids:
- SOP-004
- SOP-006
tags:
- travel-false-positive
- legitimate-travel
- international
---

# CASE-2026-0047: Travel-Related False Positive

## Summary

A transaction of $525.87 was authorized at hotel or restaurant POS, Auckland, New Zealand, in Auckland, New Zealand (~8,200 km from home address), and was automatically flagged for review due to the distance from the cardholder's home address in Tucson, AZ.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-16 |
| Amount (USD) | $525.87 |
| Merchant / channel | hotel or restaurant POS, Auckland, New Zealand |
| Customer region | Tucson, AZ |
| Transaction region | Auckland, New Zealand (~8,200 km from home address) |
| Assigned analyst | M. Chen |
| Related SOPs | SOP-004, SOP-006 |

## Investigation Notes

M. Chen found a matching travel notification filed by the cardholder three days before departure, covering the transaction date and destination country.

## Resolution

The alert was closed as a false positive per SOP-004. No card action was taken. The account was flagged with a temporary travel context so similar transactions in the same region over the following two weeks bypass the distance-based rule.

## Outcome

**False Positive** (risk level: low)

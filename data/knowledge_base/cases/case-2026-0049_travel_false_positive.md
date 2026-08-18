---
document_id: CASE-2026-0049
type: case
category: travel_false_positive
risk_level: low
outcome: false_positive
date_reported: '2026-03-16'
amount_usd: 231.02
merchant_category: in_person_pos
customer_region: Tucson, AZ
transaction_region: Auckland, New Zealand (~8,200 km from home address)
analyst: R. Novak
related_sop_ids:
- SOP-004
- SOP-006
tags:
- travel-false-positive
- legitimate-travel
- international
---

# CASE-2026-0049: Travel-Related False Positive

## Summary

A transaction of $231.02 was authorized at hotel or restaurant POS, Auckland, New Zealand, in Auckland, New Zealand (~8,200 km from home address), and was automatically flagged for review due to the distance from the cardholder's home address in Tucson, AZ.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-16 |
| Amount (USD) | $231.02 |
| Merchant / channel | hotel or restaurant POS, Auckland, New Zealand |
| Customer region | Tucson, AZ |
| Transaction region | Auckland, New Zealand (~8,200 km from home address) |
| Assigned analyst | R. Novak |
| Related SOPs | SOP-004, SOP-006 |

## Investigation Notes

R. Novak reached the cardholder directly, who confirmed they were on vacation and recognized the merchant. The cardholder had not filed a travel notification but had no difficulty verifying the transaction.

## Resolution

The alert was closed as a false positive per SOP-004. No card action was taken. The account was flagged with a temporary travel context so similar transactions in the same region over the following two weeks bypass the distance-based rule.

## Outcome

**False Positive** (risk level: low)

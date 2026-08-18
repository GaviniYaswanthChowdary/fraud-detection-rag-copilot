---
document_id: CASE-2026-0044
type: case
category: travel_false_positive
risk_level: low
outcome: false_positive
date_reported: '2026-04-21'
amount_usd: 898.7
merchant_category: in_person_pos
customer_region: Sacramento, CA
transaction_region: Lisbon, Portugal (~5,600 km from home address)
analyst: M. Chen
related_sop_ids:
- SOP-004
- SOP-006
tags:
- travel-false-positive
- legitimate-travel
- international
---

# CASE-2026-0044: Travel-Related False Positive

## Summary

A transaction of $898.70 was authorized at hotel or restaurant POS, Lisbon, Portugal, in Lisbon, Portugal (~5,600 km from home address), and was automatically flagged for review due to the distance from the cardholder's home address in Sacramento, CA.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-21 |
| Amount (USD) | $898.70 |
| Merchant / channel | hotel or restaurant POS, Lisbon, Portugal |
| Customer region | Sacramento, CA |
| Transaction region | Lisbon, Portugal (~5,600 km from home address) |
| Assigned analyst | M. Chen |
| Related SOPs | SOP-004, SOP-006 |

## Investigation Notes

M. Chen reached the cardholder directly, who confirmed they were on vacation and recognized the merchant. The cardholder had not filed a travel notification but had no difficulty verifying the transaction.

## Resolution

The alert was closed as a false positive per SOP-004. No card action was taken. The account was flagged with a temporary travel context so similar transactions in the same region over the following two weeks bypass the distance-based rule.

## Outcome

**False Positive** (risk level: low)

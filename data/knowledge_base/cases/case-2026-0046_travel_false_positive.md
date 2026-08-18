---
document_id: CASE-2026-0046
type: case
category: travel_false_positive
risk_level: low
outcome: false_positive
date_reported: '2026-05-18'
amount_usd: 516.3
merchant_category: in_person_pos
customer_region: Boise, ID
transaction_region: Vancouver, Canada (~2,400 km from home address)
analyst: N. Haddad
related_sop_ids:
- SOP-004
- SOP-006
tags:
- travel-false-positive
- legitimate-travel
- international
---

# CASE-2026-0046: Travel-Related False Positive

## Summary

A transaction of $516.30 was authorized at hotel or restaurant POS, Vancouver, Canada, in Vancouver, Canada (~2,400 km from home address), and was automatically flagged for review due to the distance from the cardholder's home address in Boise, ID.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-18 |
| Amount (USD) | $516.30 |
| Merchant / channel | hotel or restaurant POS, Vancouver, Canada |
| Customer region | Boise, ID |
| Transaction region | Vancouver, Canada (~2,400 km from home address) |
| Assigned analyst | N. Haddad |
| Related SOPs | SOP-004, SOP-006 |

## Investigation Notes

N. Haddad reached the cardholder directly, who confirmed they were on vacation and recognized the merchant. The cardholder had not filed a travel notification but had no difficulty verifying the transaction.

## Resolution

The alert was closed as a false positive per SOP-004. No card action was taken. The account was flagged with a temporary travel context so similar transactions in the same region over the following two weeks bypass the distance-based rule.

## Outcome

**False Positive** (risk level: low)

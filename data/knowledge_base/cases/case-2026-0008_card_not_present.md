---
document_id: CASE-2026-0008
type: case
category: card_not_present
risk_level: medium
outcome: false_positive
date_reported: '2026-03-19'
amount_usd: 1436.36
merchant_category: gambling
customer_region: Richmond, VA
transaction_region: online (no ship-to address on file)
analyst: M. Chen
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- gambling
---

# CASE-2026-0008: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $1,436.36 was placed at BetHaven Sportsbook (gambling) without the card being physically present. The cardholder's account is based in Richmond, VA; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-19 |
| Amount (USD) | $1,436.36 |
| Merchant / channel | BetHaven Sportsbook |
| Customer region | Richmond, VA |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | M. Chen |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The transaction was flagged for review after the fraud model returned an elevated risk score driven primarily by merchant category and the absence of a card-present signal. M. Chen contacted the cardholder via the phone number on file; the cardholder did not recognize the merchant or the purchase.

## Resolution

The cardholder confirmed making the purchase using a gift card or promotional code that did not match their usual spending pattern. The alert was closed as a false positive and the account's baseline spending profile was updated to reduce recurrence for similar purchases.

## Outcome

**False Positive** (risk level: medium)

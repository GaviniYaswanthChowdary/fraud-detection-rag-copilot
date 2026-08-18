---
document_id: CASE-2026-0002
type: case
category: card_not_present
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-03-27'
amount_usd: 192.46
merchant_category: gambling
customer_region: Sacramento, CA
transaction_region: online (no ship-to address on file)
analyst: S. Patel
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- gambling
---

# CASE-2026-0002: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $192.46 was placed at LuckyStreak Casino Online (gambling) without the card being physically present. The cardholder's account is based in Sacramento, CA; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-27 |
| Amount (USD) | $192.46 |
| Merchant / channel | LuckyStreak Casino Online |
| Customer region | Sacramento, CA |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | S. Patel |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The transaction was flagged for review after the fraud model returned an elevated risk score driven primarily by merchant category and the absence of a card-present signal. S. Patel contacted the cardholder via the phone number on file; the cardholder did not recognize the merchant or the purchase.

## Resolution

The cardholder confirmed the purchase was unauthorized. The card was blocked, a replacement issued, and the transaction was submitted for reversal per SOP-001. A fraud case was opened and the merchant category was added to enhanced monitoring for this account.

## Outcome

**Confirmed Fraud** (risk level: high)

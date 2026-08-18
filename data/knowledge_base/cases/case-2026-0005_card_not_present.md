---
document_id: CASE-2026-0005
type: case
category: card_not_present
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-02-20'
amount_usd: 610.92
merchant_category: jewelry
customer_region: Madison, WI
transaction_region: online (no ship-to address on file)
analyst: M. Chen
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- jewelry
---

# CASE-2026-0005: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $610.92 was placed at Aurelia Fine Jewelry (jewelry) without the card being physically present. The cardholder's account is based in Madison, WI; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-20 |
| Amount (USD) | $610.92 |
| Merchant / channel | Aurelia Fine Jewelry |
| Customer region | Madison, WI |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | M. Chen |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The transaction was flagged for review after the fraud model returned an elevated risk score driven primarily by merchant category and the absence of a card-present signal. M. Chen contacted the cardholder via the phone number on file; the cardholder did not recognize the merchant or the purchase.

## Resolution

The cardholder confirmed the purchase was unauthorized. The card was blocked, a replacement issued, and the transaction was submitted for reversal per SOP-001. A fraud case was opened and the merchant category was added to enhanced monitoring for this account.

## Outcome

**Confirmed Fraud** (risk level: high)

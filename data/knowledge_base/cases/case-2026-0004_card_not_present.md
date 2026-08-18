---
document_id: CASE-2026-0004
type: case
category: card_not_present
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-03-08'
amount_usd: 1965.5
merchant_category: electronics
customer_region: Columbus, OH
transaction_region: online (no ship-to address on file)
analyst: K. Okafor
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- electronics
---

# CASE-2026-0004: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $1,965.50 was placed at TechOutlet Direct (electronics) without the card being physically present. The cardholder's account is based in Columbus, OH; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-08 |
| Amount (USD) | $1,965.50 |
| Merchant / channel | TechOutlet Direct |
| Customer region | Columbus, OH |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | K. Okafor |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The purchase amount was significantly above the account's typical spend for this merchant category. K. Okafor cross-referenced the device fingerprint against the account's known devices and found no match.

## Resolution

The cardholder confirmed the purchase was unauthorized. The card was blocked, a replacement issued, and the transaction was submitted for reversal per SOP-001. A fraud case was opened and the merchant category was added to enhanced monitoring for this account.

## Outcome

**Confirmed Fraud** (risk level: high)

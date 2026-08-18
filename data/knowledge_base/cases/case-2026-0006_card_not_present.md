---
document_id: CASE-2026-0006
type: case
category: card_not_present
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-05-20'
amount_usd: 904.22
merchant_category: jewelry
customer_region: Boise, ID
transaction_region: online (no ship-to address on file)
analyst: J. Alvarez
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- jewelry
---

# CASE-2026-0006: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $904.22 was placed at Aurelia Fine Jewelry (jewelry) without the card being physically present. The cardholder's account is based in Boise, ID; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-20 |
| Amount (USD) | $904.22 |
| Merchant / channel | Aurelia Fine Jewelry |
| Customer region | Boise, ID |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | J. Alvarez |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The purchase amount was significantly above the account's typical spend for this merchant category. J. Alvarez cross-referenced the device fingerprint against the account's known devices and found no match.

## Resolution

The cardholder confirmed the purchase was unauthorized. The card was blocked, a replacement issued, and the transaction was submitted for reversal per SOP-001. A fraud case was opened and the merchant category was added to enhanced monitoring for this account.

## Outcome

**Confirmed Fraud** (risk level: high)

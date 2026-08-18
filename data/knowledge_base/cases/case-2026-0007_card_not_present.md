---
document_id: CASE-2026-0007
type: case
category: card_not_present
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-05-30'
amount_usd: 983.06
merchant_category: jewelry
customer_region: Albuquerque, NM
transaction_region: online (no ship-to address on file)
analyst: R. Novak
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- jewelry
---

# CASE-2026-0007: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $983.06 was placed at Sterling & Vance Jewelers (jewelry) without the card being physically present. The cardholder's account is based in Albuquerque, NM; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-30 |
| Amount (USD) | $983.06 |
| Merchant / channel | Sterling & Vance Jewelers |
| Customer region | Albuquerque, NM |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | R. Novak |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The purchase amount was significantly above the account's typical spend for this merchant category. R. Novak cross-referenced the device fingerprint against the account's known devices and found no match.

## Resolution

The cardholder confirmed the purchase was unauthorized. The card was blocked, a replacement issued, and the transaction was submitted for reversal per SOP-001. A fraud case was opened and the merchant category was added to enhanced monitoring for this account.

## Outcome

**Confirmed Fraud** (risk level: high)

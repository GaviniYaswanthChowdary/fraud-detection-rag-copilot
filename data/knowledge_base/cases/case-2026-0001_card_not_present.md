---
document_id: CASE-2026-0001
type: case
category: card_not_present
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-03-08'
amount_usd: 678.35
merchant_category: crypto_exchange
customer_region: Tampa, FL
transaction_region: online (no ship-to address on file)
analyst: M. Chen
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- crypto-exchange
---

# CASE-2026-0001: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $678.35 was placed at NovaChain Digital Assets (crypto exchange) without the card being physically present. The cardholder's account is based in Tampa, FL; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-08 |
| Amount (USD) | $678.35 |
| Merchant / channel | NovaChain Digital Assets |
| Customer region | Tampa, FL |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | M. Chen |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The purchase amount was significantly above the account's typical spend for this merchant category. M. Chen cross-referenced the device fingerprint against the account's known devices and found no match.

## Resolution

The cardholder confirmed the purchase was unauthorized. The card was blocked, a replacement issued, and the transaction was submitted for reversal per SOP-001. A fraud case was opened and the merchant category was added to enhanced monitoring for this account.

## Outcome

**Confirmed Fraud** (risk level: high)

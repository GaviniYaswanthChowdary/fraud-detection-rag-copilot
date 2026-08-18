---
document_id: CASE-2026-0012
type: case
category: card_not_present
risk_level: high
outcome: confirmed_fraud
date_reported: '2026-03-21'
amount_usd: 735.48
merchant_category: electronics
customer_region: Tucson, AZ
transaction_region: online (no ship-to address on file)
analyst: "L. Bergstr\xF6m"
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- electronics
---

# CASE-2026-0012: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $735.48 was placed at TechOutlet Direct (electronics) without the card being physically present. The cardholder's account is based in Tucson, AZ; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-21 |
| Amount (USD) | $735.48 |
| Merchant / channel | TechOutlet Direct |
| Customer region | Tucson, AZ |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | L. Bergström |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The transaction was flagged for review after the fraud model returned an elevated risk score driven primarily by merchant category and the absence of a card-present signal. L. Bergström contacted the cardholder via the phone number on file; the cardholder did not recognize the merchant or the purchase.

## Resolution

The cardholder confirmed the purchase was unauthorized. The card was blocked, a replacement issued, and the transaction was submitted for reversal per SOP-001. A fraud case was opened and the merchant category was added to enhanced monitoring for this account.

## Outcome

**Confirmed Fraud** (risk level: high)

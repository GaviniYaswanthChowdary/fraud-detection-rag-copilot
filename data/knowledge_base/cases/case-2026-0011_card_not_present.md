---
document_id: CASE-2026-0011
type: case
category: card_not_present
risk_level: high
outcome: chargeback_approved
date_reported: '2026-04-29'
amount_usd: 1597.52
merchant_category: gift_cards
customer_region: Portland, ME
transaction_region: online (no ship-to address on file)
analyst: K. Okafor
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- gift-cards
---

# CASE-2026-0011: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $1,597.52 was placed at GiftHub Instant Codes (gift cards) without the card being physically present. The cardholder's account is based in Portland, ME; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-29 |
| Amount (USD) | $1,597.52 |
| Merchant / channel | GiftHub Instant Codes |
| Customer region | Portland, ME |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | K. Okafor |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The purchase amount was significantly above the account's typical spend for this merchant category. K. Okafor cross-referenced the device fingerprint against the account's known devices and found no match.

## Resolution

The cardholder disputed the charge; documentation (no matching IP geolocation, no prior merchant history, cardholder statement of non-recognition) supported the dispute. The chargeback was filed and approved per SOP-001.

## Outcome

**Chargeback Approved** (risk level: high)

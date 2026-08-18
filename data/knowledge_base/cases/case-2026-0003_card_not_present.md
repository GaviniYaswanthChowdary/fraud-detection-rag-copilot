---
document_id: CASE-2026-0003
type: case
category: card_not_present
risk_level: high
outcome: chargeback_approved
date_reported: '2026-04-13'
amount_usd: 573.35
merchant_category: gambling
customer_region: Tucson, AZ
transaction_region: online (no ship-to address on file)
analyst: "L. Bergstr\xF6m"
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- gambling
---

# CASE-2026-0003: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $573.35 was placed at LuckyStreak Casino Online (gambling) without the card being physically present. The cardholder's account is based in Tucson, AZ; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-13 |
| Amount (USD) | $573.35 |
| Merchant / channel | LuckyStreak Casino Online |
| Customer region | Tucson, AZ |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | L. Bergström |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

Automated monitoring flagged the order for a delivery/settlement address that did not match any address previously used on the account. L. Bergström reviewed the account's 90-day transaction history and found no prior activity at this merchant or merchant category.

## Resolution

The cardholder disputed the charge; documentation (no matching IP geolocation, no prior merchant history, cardholder statement of non-recognition) supported the dispute. The chargeback was filed and approved per SOP-001.

## Outcome

**Chargeback Approved** (risk level: high)

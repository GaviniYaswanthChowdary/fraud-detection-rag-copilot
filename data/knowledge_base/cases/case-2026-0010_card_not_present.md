---
document_id: CASE-2026-0010
type: case
category: card_not_present
risk_level: high
outcome: chargeback_approved
date_reported: '2026-03-19'
amount_usd: 490.85
merchant_category: jewelry
customer_region: Madison, WI
transaction_region: online (no ship-to address on file)
analyst: S. Patel
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- jewelry
---

# CASE-2026-0010: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $490.85 was placed at Sterling & Vance Jewelers (jewelry) without the card being physically present. The cardholder's account is based in Madison, WI; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-19 |
| Amount (USD) | $490.85 |
| Merchant / channel | Sterling & Vance Jewelers |
| Customer region | Madison, WI |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | S. Patel |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

The purchase amount was significantly above the account's typical spend for this merchant category. S. Patel cross-referenced the device fingerprint against the account's known devices and found no match.

## Resolution

The cardholder disputed the charge; documentation (no matching IP geolocation, no prior merchant history, cardholder statement of non-recognition) supported the dispute. The chargeback was filed and approved per SOP-001.

## Outcome

**Chargeback Approved** (risk level: high)

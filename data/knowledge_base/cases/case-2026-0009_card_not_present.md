---
document_id: CASE-2026-0009
type: case
category: card_not_present
risk_level: high
outcome: chargeback_approved
date_reported: '2026-02-11'
amount_usd: 2070.12
merchant_category: electronics
customer_region: Sacramento, CA
transaction_region: online (no ship-to address on file)
analyst: D. Kowalski
related_sop_ids:
- SOP-001
- SOP-007
tags:
- card-not-present
- cnp-fraud
- electronics
---

# CASE-2026-0009: Card-Not-Present Transaction

## Summary

A card-not-present purchase of $2,070.12 was placed at TechOutlet Direct (electronics) without the card being physically present. The cardholder's account is based in Sacramento, CA; no shipping address matching the cardholder's profile was associated with the order.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-11 |
| Amount (USD) | $2,070.12 |
| Merchant / channel | TechOutlet Direct |
| Customer region | Sacramento, CA |
| Transaction region | online (no ship-to address on file) |
| Assigned analyst | D. Kowalski |
| Related SOPs | SOP-001, SOP-007 |

## Investigation Notes

Automated monitoring flagged the order for a delivery/settlement address that did not match any address previously used on the account. D. Kowalski reviewed the account's 90-day transaction history and found no prior activity at this merchant or merchant category.

## Resolution

The cardholder disputed the charge; documentation (no matching IP geolocation, no prior merchant history, cardholder statement of non-recognition) supported the dispute. The chargeback was filed and approved per SOP-001.

## Outcome

**Chargeback Approved** (risk level: high)

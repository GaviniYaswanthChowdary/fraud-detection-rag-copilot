---
document_id: CASE-2026-0019
type: case
category: account_takeover
risk_level: high
outcome: fraud_prevented
date_reported: '2026-02-15'
amount_usd: 4217.58
merchant_category: account_channel
customer_region: Tucson, AZ
transaction_region: Madison, WI
analyst: M. Chen
related_sop_ids:
- SOP-002
- SOP-006
- SOP-007
tags:
- account-takeover
- ato
- credential-compromise
---

# CASE-2026-0019: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the phone banking IVR, resulting in an outbound transfer/payment attempt of $4,217.58. The account holder is based in Tucson, AZ.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-15 |
| Amount (USD) | $4,217.58 |
| Merchant / channel | phone banking IVR |
| Customer region | Tucson, AZ |
| Transaction region | Madison, WI |
| Assigned analyst | M. Chen |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

M. Chen identified that account login occurred at an unusual hour relative to the customer's typical usage pattern, with a new payee added to the account within minutes of login, before any transaction was attempted.

## Resolution

The outbound payment was held for step-up verification before settlement. The customer could not complete out-of-band verification, confirming the takeover attempt. No funds left the account. Credentials were reset and the account was placed under enhanced monitoring.

## Outcome

**Fraud Prevented** (risk level: high)

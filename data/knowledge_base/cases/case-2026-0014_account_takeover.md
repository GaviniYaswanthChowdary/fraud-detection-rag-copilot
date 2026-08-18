---
document_id: CASE-2026-0014
type: case
category: account_takeover
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-02-28'
amount_usd: 5513.56
merchant_category: account_channel
customer_region: Providence, RI
transaction_region: Tucson, AZ
analyst: A. Reyes
related_sop_ids:
- SOP-002
- SOP-006
- SOP-007
tags:
- account-takeover
- ato
- credential-compromise
---

# CASE-2026-0014: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the phone banking IVR, resulting in an outbound transfer/payment attempt of $5,513.56. The account holder is based in Providence, RI.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-28 |
| Amount (USD) | $5,513.56 |
| Merchant / channel | phone banking IVR |
| Customer region | Providence, RI |
| Transaction region | Tucson, AZ |
| Assigned analyst | A. Reyes |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

A. Reyes identified that account login occurred at an unusual hour relative to the customer's typical usage pattern, with a new payee added to the account within minutes of login, before any transaction was attempted.

## Resolution

Customer verification via out-of-band callback (per SOP-006) confirmed the account holder did not initiate the session. Account access was suspended, credentials reset, the outbound payment was reversed where possible, and a SAR was filed per SOP-008.

## Outcome

**Confirmed Fraud** (risk level: critical)

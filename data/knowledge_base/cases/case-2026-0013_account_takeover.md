---
document_id: CASE-2026-0013
type: case
category: account_takeover
risk_level: high
outcome: fraud_prevented
date_reported: '2026-05-19'
amount_usd: 4702.56
merchant_category: account_channel
customer_region: Providence, RI
transaction_region: Columbus, OH
analyst: T. Whitfield
related_sop_ids:
- SOP-002
- SOP-006
- SOP-007
tags:
- account-takeover
- ato
- credential-compromise
---

# CASE-2026-0013: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the mobile banking app, resulting in an outbound transfer/payment attempt of $4,702.56. The account holder is based in Providence, RI.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-19 |
| Amount (USD) | $4,702.56 |
| Merchant / channel | mobile banking app |
| Customer region | Providence, RI |
| Transaction region | Columbus, OH |
| Assigned analyst | T. Whitfield |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

T. Whitfield identified that account login occurred at an unusual hour relative to the customer's typical usage pattern, with a new payee added to the account within minutes of login, before any transaction was attempted.

## Resolution

The outbound payment was held for step-up verification before settlement. The customer could not complete out-of-band verification, confirming the takeover attempt. No funds left the account. Credentials were reset and the account was placed under enhanced monitoring.

## Outcome

**Fraud Prevented** (risk level: high)

---
document_id: CASE-2026-0017
type: case
category: account_takeover
risk_level: high
outcome: fraud_prevented
date_reported: '2026-05-08'
amount_usd: 663.85
merchant_category: account_channel
customer_region: Tampa, FL
transaction_region: Tucson, AZ
analyst: K. Okafor
related_sop_ids:
- SOP-002
- SOP-006
- SOP-007
tags:
- account-takeover
- ato
- credential-compromise
---

# CASE-2026-0017: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the mobile banking app, resulting in an outbound transfer/payment attempt of $663.85. The account holder is based in Tampa, FL.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-08 |
| Amount (USD) | $663.85 |
| Merchant / channel | mobile banking app |
| Customer region | Tampa, FL |
| Transaction region | Tucson, AZ |
| Assigned analyst | K. Okafor |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

Multiple failed login attempts preceded a successful login using a password reset link sent to an email address that had been changed 48 hours earlier. K. Okafor flagged the sequence as a likely full account compromise rather than a single fraudulent transaction.

## Resolution

The outbound payment was held for step-up verification before settlement. The customer could not complete out-of-band verification, confirming the takeover attempt. No funds left the account. Credentials were reset and the account was placed under enhanced monitoring.

## Outcome

**Fraud Prevented** (risk level: high)

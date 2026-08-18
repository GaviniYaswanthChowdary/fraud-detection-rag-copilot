---
document_id: CASE-2026-0023
type: case
category: account_takeover
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-03-19'
amount_usd: 5320.84
merchant_category: account_channel
customer_region: Providence, RI
transaction_region: Columbus, OH
analyst: S. Patel
related_sop_ids:
- SOP-002
- SOP-006
- SOP-007
tags:
- account-takeover
- ato
- credential-compromise
---

# CASE-2026-0023: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the phone banking IVR, resulting in an outbound transfer/payment attempt of $5,320.84. The account holder is based in Providence, RI.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-19 |
| Amount (USD) | $5,320.84 |
| Merchant / channel | phone banking IVR |
| Customer region | Providence, RI |
| Transaction region | Columbus, OH |
| Assigned analyst | S. Patel |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

Multiple failed login attempts preceded a successful login using a password reset link sent to an email address that had been changed 48 hours earlier. S. Patel flagged the sequence as a likely full account compromise rather than a single fraudulent transaction.

## Resolution

Customer verification via out-of-band callback (per SOP-006) confirmed the account holder did not initiate the session. Account access was suspended, credentials reset, the outbound payment was reversed where possible, and a SAR was filed per SOP-008.

## Outcome

**Confirmed Fraud** (risk level: critical)

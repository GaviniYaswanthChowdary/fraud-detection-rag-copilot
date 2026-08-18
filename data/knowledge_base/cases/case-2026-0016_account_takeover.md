---
document_id: CASE-2026-0016
type: case
category: account_takeover
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-04-16'
amount_usd: 2799.23
merchant_category: account_channel
customer_region: Madison, WI
transaction_region: Providence, RI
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

# CASE-2026-0016: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the web account dashboard, resulting in an outbound transfer/payment attempt of $2,799.23. The account holder is based in Madison, WI.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-16 |
| Amount (USD) | $2,799.23 |
| Merchant / channel | web account dashboard |
| Customer region | Madison, WI |
| Transaction region | Providence, RI |
| Assigned analyst | K. Okafor |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

Multiple failed login attempts preceded a successful login using a password reset link sent to an email address that had been changed 48 hours earlier. K. Okafor flagged the sequence as a likely full account compromise rather than a single fraudulent transaction.

## Resolution

Customer verification via out-of-band callback (per SOP-006) confirmed the account holder did not initiate the session. Account access was suspended, credentials reset, the outbound payment was reversed where possible, and a SAR was filed per SOP-008.

## Outcome

**Confirmed Fraud** (risk level: critical)

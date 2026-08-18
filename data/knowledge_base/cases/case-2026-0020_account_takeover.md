---
document_id: CASE-2026-0020
type: case
category: account_takeover
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-03-31'
amount_usd: 418.17
merchant_category: account_channel
customer_region: Albuquerque, NM
transaction_region: Tampa, FL
analyst: "L. Bergstr\xF6m"
related_sop_ids:
- SOP-002
- SOP-006
- SOP-007
tags:
- account-takeover
- ato
- credential-compromise
---

# CASE-2026-0020: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the phone banking IVR, resulting in an outbound transfer/payment attempt of $418.17. The account holder is based in Albuquerque, NM.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-03-31 |
| Amount (USD) | $418.17 |
| Merchant / channel | phone banking IVR |
| Customer region | Albuquerque, NM |
| Transaction region | Tampa, FL |
| Assigned analyst | L. Bergström |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

L. Bergström noted the session originated from a device and IP address never previously associated with the account, immediately followed by a change to the registered phone number and a large outbound payment -- a sequence consistent with credential-stuffing followed by account takeover.

## Resolution

Customer verification via out-of-band callback (per SOP-006) confirmed the account holder did not initiate the session. Account access was suspended, credentials reset, the outbound payment was reversed where possible, and a SAR was filed per SOP-008.

## Outcome

**Confirmed Fraud** (risk level: critical)

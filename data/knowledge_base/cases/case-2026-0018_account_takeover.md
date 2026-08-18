---
document_id: CASE-2026-0018
type: case
category: account_takeover
risk_level: critical
outcome: confirmed_fraud
date_reported: '2026-02-09'
amount_usd: 2554.7
merchant_category: account_channel
customer_region: Albuquerque, NM
transaction_region: Boise, ID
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

# CASE-2026-0018: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the web account dashboard, resulting in an outbound transfer/payment attempt of $2,554.70. The account holder is based in Albuquerque, NM.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-09 |
| Amount (USD) | $2,554.70 |
| Merchant / channel | web account dashboard |
| Customer region | Albuquerque, NM |
| Transaction region | Boise, ID |
| Assigned analyst | L. Bergström |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

L. Bergström noted the session originated from a device and IP address never previously associated with the account, immediately followed by a change to the registered phone number and a large outbound payment -- a sequence consistent with credential-stuffing followed by account takeover.

## Resolution

Customer verification via out-of-band callback (per SOP-006) confirmed the account holder did not initiate the session. Account access was suspended, credentials reset, the outbound payment was reversed where possible, and a SAR was filed per SOP-008.

## Outcome

**Confirmed Fraud** (risk level: critical)

---
document_id: CASE-2026-0015
type: case
category: account_takeover
risk_level: high
outcome: under_investigation
date_reported: '2026-04-24'
amount_usd: 2969.57
merchant_category: account_channel
customer_region: Tampa, FL
transaction_region: Providence, RI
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

# CASE-2026-0015: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the phone banking IVR, resulting in an outbound transfer/payment attempt of $2,969.57. The account holder is based in Tampa, FL.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-24 |
| Amount (USD) | $2,969.57 |
| Merchant / channel | phone banking IVR |
| Customer region | Tampa, FL |
| Transaction region | Providence, RI |
| Assigned analyst | L. Bergström |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

Multiple failed login attempts preceded a successful login using a password reset link sent to an email address that had been changed 48 hours earlier. L. Bergström flagged the sequence as a likely full account compromise rather than a single fraudulent transaction.

## Resolution

Initial customer contact was inconclusive; the customer was traveling and could not immediately confirm the device used. The account remains under a temporary transaction hold pending a follow-up verification call within the SLA window defined in SOP-007.

## Outcome

**Under Investigation** (risk level: high)

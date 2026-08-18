---
document_id: CASE-2026-0024
type: case
category: account_takeover
risk_level: high
outcome: under_investigation
date_reported: '2026-02-11'
amount_usd: 4498.68
merchant_category: account_channel
customer_region: Albuquerque, NM
transaction_region: Tampa, FL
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

# CASE-2026-0024: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the mobile banking app, resulting in an outbound transfer/payment attempt of $4,498.68. The account holder is based in Albuquerque, NM.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-02-11 |
| Amount (USD) | $4,498.68 |
| Merchant / channel | mobile banking app |
| Customer region | Albuquerque, NM |
| Transaction region | Tampa, FL |
| Assigned analyst | K. Okafor |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

Multiple failed login attempts preceded a successful login using a password reset link sent to an email address that had been changed 48 hours earlier. K. Okafor flagged the sequence as a likely full account compromise rather than a single fraudulent transaction.

## Resolution

Initial customer contact was inconclusive; the customer was traveling and could not immediately confirm the device used. The account remains under a temporary transaction hold pending a follow-up verification call within the SLA window defined in SOP-007.

## Outcome

**Under Investigation** (risk level: high)

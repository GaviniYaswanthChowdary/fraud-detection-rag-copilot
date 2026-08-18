---
document_id: CASE-2026-0022
type: case
category: account_takeover
risk_level: high
outcome: under_investigation
date_reported: '2026-05-30'
amount_usd: 3369.98
merchant_category: account_channel
customer_region: Portland, ME
transaction_region: Madison, WI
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

# CASE-2026-0022: Account Takeover

## Summary

Suspicious activity was detected on an account accessed via the mobile banking app, resulting in an outbound transfer/payment attempt of $3,369.98. The account holder is based in Portland, ME.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-05-30 |
| Amount (USD) | $3,369.98 |
| Merchant / channel | mobile banking app |
| Customer region | Portland, ME |
| Transaction region | Madison, WI |
| Assigned analyst | A. Reyes |
| Related SOPs | SOP-002, SOP-006, SOP-007 |

## Investigation Notes

A. Reyes noted the session originated from a device and IP address never previously associated with the account, immediately followed by a change to the registered phone number and a large outbound payment -- a sequence consistent with credential-stuffing followed by account takeover.

## Resolution

Initial customer contact was inconclusive; the customer was traveling and could not immediately confirm the device used. The account remains under a temporary transaction hold pending a follow-up verification call within the SLA window defined in SOP-007.

## Outcome

**Under Investigation** (risk level: high)

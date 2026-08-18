---
document_id: CASE-2026-0042
type: case
category: travel_fraud
risk_level: critical
outcome: chargeback_approved
date_reported: '2026-04-14'
amount_usd: 1768.35
merchant_category: in_person_pos
customer_region: Boise, ID
transaction_region: Bucharest, Romania (~7,900 km from home address)
analyst: S. Patel
related_sop_ids:
- SOP-004
- SOP-005
- SOP-007
tags:
- travel-fraud
- impossible-travel
- international
---

# CASE-2026-0042: Cross-Border Travel Fraud

## Summary

A transaction of $1,768.35 was authorized at point-of-sale terminal, Bucharest, Romania, in Bucharest, Romania (~7,900 km from home address). The cardholder's home address and prior transaction history are both based in Boise, ID, with no travel notification on file.

## Transaction Details

| Field | Value |
|---|---|
| Date reported | 2026-04-14 |
| Amount (USD) | $1,768.35 |
| Merchant / channel | point-of-sale terminal, Bucharest, Romania |
| Customer region | Boise, ID |
| Transaction region | Bucharest, Romania (~7,900 km from home address) |
| Assigned analyst | S. Patel |
| Related SOPs | SOP-004, SOP-005, SOP-007 |

## Investigation Notes

S. Patel confirmed no travel notification, no recent card-present transaction along a plausible travel route, and no prior account history in the region -- three independent signals consistent with a cloned or stolen physical card used abroad.

## Resolution

The cardholder disputed the charge and provided a passport/travel record confirming they were in Boise, ID, not the transaction location, at the time of authorization. The chargeback was approved per SOP-005.

## Outcome

**Chargeback Approved** (risk level: critical)

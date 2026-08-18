---
document_id: SOP-004
type: policy
category: investigation_procedure
risk_level: medium
tags: [travel, false-positive, impossible-travel, international]
owner: Fraud Operations
effective_date: 2026-01-05
related_sop_ids: [SOP-005, SOP-006]
---

# SOP-004: International Travel Notification & False Positive Handling

## Purpose

Distinguishes legitimate international/out-of-region spending from
travel-pattern fraud, and defines how travel notifications reduce
unnecessary alerts without disabling fraud detection entirely.

## The Core Distinction

Distance from home alone is not a fraud signal -- it is a fraud *risk
factor* that must be combined with corroborating evidence before being
treated as fraud. Two transactions with an identical "distance from home"
feature value can have opposite outcomes: one is a customer on vacation,
the other is a cloned card used abroad. This SOP exists because that
distinction cannot be made from the transaction record alone.

## "Impossible Travel" Criteria

A transaction should be treated as high-confidence fraud on travel
grounds only when the following holds: the elapsed time between this
transaction and the account's immediately preceding transaction is less
than the minimum physically possible travel time between the two
locations (accounting for commercial flight times plus reasonable
ground transit). A transaction in Kyiv nine hours after a transaction in
Ohio meets this criteria; a transaction in Kyiv nine days after a
transaction in Ohio does not, on its own.

## Travel Notifications

Customers may file a travel notification (dates, destination countries)
through the mobile app or by calling in. A valid, unexpired travel
notification covering the transaction date and country should suppress
the distance-based risk signal for that account entirely -- do not
re-flag a transaction the customer has already told the bank to expect.

## Procedure When No Travel Notification Exists

1. **Check for a travel itinerary in recent transaction history**: an
   airline charge, hotel pre-authorization, or airport merchant charge on
   the same card in the days immediately prior is strong corroborating
   evidence of legitimate travel, even without a formal notification.
2. **Apply the impossible-travel time check** described above.
3. **If ambiguous, contact the customer per SOP-006** rather than
   defaulting to either a block or an auto-clear. A single phone
   confirmation resolves the case with certainty that transaction data
   alone cannot provide.
4. **After resolution**, if the alert is closed as a false positive, add
   a temporary regional exception to the account (typically two weeks)
   so that follow-on transactions in the same region are not repeatedly
   re-flagged for the same trip.

## Why This Matters for Model-Assisted Review

An ML risk score built on transaction features (see the fraud detection
model's `distance_from_home_km` and `distance_from_last_txn_km` features)
will rank both a real travel-fraud case and a legitimate vacation
purchase similarly high, because both share the same feature signature.
The model's role is to surface the transaction for review, not to make
the final travel/fraud determination -- that determination depends on
context (notifications, itinerary evidence, direct customer contact)
that lives in this SOP and in case history, not in the transaction row.

## Related SOPs

SOP-005 (chargeback disputes for confirmed travel fraud), SOP-006
(customer verification standards).

---
document_id: SOP-003
type: policy
category: investigation_procedure
risk_level: high
tags: [velocity-burst, card-testing, automated-fraud, thresholds]
owner: Fraud Operations
effective_date: 2026-01-05
related_sop_ids: [SOP-001, SOP-007]
---

# SOP-003: Velocity / Card Testing Detection & Response

## Purpose

Defines detection thresholds and response procedure for "card testing" --
automated attempts to validate stolen card numbers via a rapid burst of
small transactions -- and for velocity-based cash-out attempts using an
already-compromised card.

## Background

Card testing is typically automated: a script submits many low-value
authorizations against a merchant with weak fraud controls to determine
which stolen card numbers are still active, before using validated cards
elsewhere for larger purchases. It is characterized by transaction count,
not transaction value, which is why it requires separate thresholds from
the amount-based rules used elsewhere in this manual.

## Velocity Thresholds

An automatic soft block is triggered when any of the following is
exceeded within a rolling one-hour window:

- More than 8 authorization attempts against a single card, regardless of approval/decline outcome.
- More than 5 attempts at merchant categories flagged high-risk for
  testing (gift cards, cryptocurrency exchanges, online retail with
  instant digital fulfillment).
- More than 3 distinct merchants charged within 10 minutes.

A soft block declines further authorizations but does not require manual
review to reverse -- the cardholder can call in to lift it once verified.

## Procedure

1. **Automatic block review.** Once the soft block has engaged, an
   analyst reviews the burst pattern within the SLA window (SOP-007) to
   decide whether to uphold the block or escalate to a full card reissue.
2. **Pattern classification.**
   - *Card testing signature*: many small (typically under $5) attempts,
     mostly declined, at merchant categories with low individual
     transaction friction.
   - *Cash-out signature*: fewer, larger attempts, often increasing in
     value across the burst, suggesting the attacker is probing the
     account's available limit rather than testing card validity.
3. **Settled-transaction handling.** Any transactions in the burst that
   settled before the block engaged must be treated as confirmed
   unauthorized activity requiring customer contact and, if confirmed,
   reversal per SOP-001's chargeback path -- do not assume settled
   transactions are automatically fraudulent without contacting the
   cardholder, since legitimate rapid repeat purchases (e.g., a customer
   buying multiple gift cards for different recipients) can occasionally
   trigger the same thresholds.
4. **Card action.** If any transaction in the burst settled, reissue the
   card. If the block prevented all attempts from succeeding, a reissue
   is still recommended but not mandatory -- document the analyst's
   rationale either way.

## False Positive Note

Legitimate high-velocity behavior does occur (holiday gift-card
purchasing, business accounts making batch payments). Analysts should
check whether the account has a documented pattern of legitimate
high-velocity purchases before treating the burst as confirmed fraud.

## Related SOPs

SOP-001 (CNP investigation, for the underlying merchant categories),
SOP-007 (escalation SLAs).

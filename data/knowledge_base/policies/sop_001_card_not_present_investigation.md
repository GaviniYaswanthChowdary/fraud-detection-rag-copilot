---
document_id: SOP-001
type: policy
category: investigation_procedure
risk_level: high
tags: [card-not-present, cnp-fraud, investigation, e-commerce]
owner: Fraud Operations
effective_date: 2026-01-05
related_sop_ids: [SOP-005, SOP-007]
---

# SOP-001: Card-Not-Present Transaction Investigation Procedure

## Purpose

Defines the standard investigation workflow for transactions flagged as
potential card-not-present (CNP) fraud, where the physical card was not
presented at the point of sale (online, phone, or mail order transactions).

## Scope

Applies to all consumer and small-business credit and debit card accounts.
Does not apply to recurring subscription billing already covered by an
active merchant agreement on file (see SOP-005 for disputes on those).

## Risk Signals

An alert should be treated as elevated-risk CNP fraud when two or more of
the following are present:

- Shipping/billing address does not match any address on the account's profile.
- Merchant category is historically high-risk for CNP fraud (electronics,
  gift cards, cryptocurrency exchanges, gambling, jewelry).
- Transaction amount is materially above the account's 30-day average for
  that merchant category.
- Device fingerprint or IP geolocation does not match any device
  previously associated with the account.
- No prior transaction history at the merchant or merchant category.

## Procedure

1. **Triage.** Confirm the alert meets at least two risk signals above
   before opening a full investigation. Single-signal alerts should be
   auto-monitored, not escalated, unless the amount exceeds $1,000.
2. **Account history review.** Pull the account's 90-day transaction
   history. Note any prior purchases at the same merchant or merchant
   category, and any recent profile changes (address, phone, email).
3. **Customer contact.** Call the phone number on file (not any number
   provided in the transaction or a linked email) per SOP-006. Ask the
   customer to confirm or deny the specific transaction without leading
   them ("Do you recognize a $842.50 charge from CoinVault Exchange on
   March 14?").
4. **Decision.**
   - If the customer confirms the purchase: close the alert, and if the
     merchant category is new for this account, note it to reduce false
     positives on future purchases there.
   - If the customer denies the purchase: block the card immediately,
     issue a replacement, and initiate transaction reversal/chargeback
     per SOP-005.
   - If the customer cannot be reached within the SLA window defined in
     SOP-007: place a temporary hold on the transaction, not the full
     account, and retry contact.

## Documentation Requirements

Every investigated case must record: risk signals present, account
history findings, contact outcome, and final resolution. This
documentation is the training and evaluation source for future model
iterations and for this system's RAG case library -- incomplete case
notes degrade both.

## Related SOPs

SOP-005 (chargeback disputes), SOP-006 (customer verification standards),
SOP-007 (escalation SLAs).

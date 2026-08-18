---
document_id: SOP-006
type: policy
category: customer_communication
risk_level: medium
tags: [verification, kba, customer-contact, phishing-prevention]
owner: Fraud Operations
effective_date: 2026-01-05
related_sop_ids: [SOP-001, SOP-002, SOP-004]
---

# SOP-006: Customer Verification & Communication Standards

## Purpose

Defines how analysts contact and verify customers during a fraud
investigation, and the knowledge-based authentication (KBA) standard used
before disclosing account details or taking instructions over the phone.

## Contact Channel Rules

- **Always** call the phone number on file in the core banking system
  prior to any recent change flagged by the current investigation. If the
  phone number itself was changed within the suspected fraud window, use
  the previously verified number from account history, not the new one.
- **Never** call a number provided within the transaction being
  investigated, a linked email signature, or any number the customer
  supplies mid-call without independent verification -- this is a common
  social-engineering vector where an attacker, having already partially
  compromised an account, provides a number they control.
- Outbound SMS may be used to prompt a callback but must never contain a
  link requesting login credentials.

## Knowledge-Based Authentication (KBA)

Before disclosing any account details or accepting instructions (e.g.,
"yes, that transaction was fraudulent, please reverse it"), verify at
least two of the following, none of which should be information the
analyst reads to the customer first:

1. Full legal name and date of birth as on file.
2. The last four digits of the account or card number the customer is
   calling about (customer states it, not the analyst).
3. A recent transaction amount or merchant the customer can identify
   without prompting.
4. The answer to a pre-configured security question, if one is set on the account.

## Question Framing

Ask non-leading questions. "Do you recognize a $842.50 charge from
CoinVault Exchange on March 14?" is correct. "We think this $842.50
crypto charge might be fraud, can you confirm?" is incorrect -- it primes
the customer's answer and produces unreliable investigation evidence.

## Handling Customer-Initiated Contact

If a customer calls in reporting suspected fraud themselves (rather than
the bank calling them), perform the same KBA standard before discussing
account details, even though the customer initiated contact -- caller ID
can be spoofed, and the customer on the line is not guaranteed to be the
account holder.

## When Verification Fails or Is Inconclusive

Do not disclose account details, do not take instructions to reverse or
release a hold, and do not confirm or deny whether an alert exists on the
account. Escalate per SOP-007 and retry contact through an alternate
verified channel.

## Related SOPs

SOP-001, SOP-002 (both require customer contact under this standard),
SOP-007 (escalation timelines when contact fails).

---
document_id: SOP-002
type: policy
category: investigation_procedure
risk_level: critical
tags: [account-takeover, ato, credential-compromise, remediation]
owner: Fraud Operations
effective_date: 2026-01-05
related_sop_ids: [SOP-006, SOP-007, SOP-008]
---

# SOP-002: Account Takeover Response & Remediation Protocol

## Purpose

Defines the response protocol when an account is suspected of having been
accessed by someone other than the authorized account holder (account
takeover, or ATO). ATO is treated as the highest-severity fraud category
because a compromised login grants an attacker persistent access, not a
single transaction.

## Scope

Applies to any account showing signs of unauthorized access via mobile
app, online banking portal, or phone banking IVR.

## Risk Signals

Any single one of the following signals is sufficient to open an ATO
investigation (unlike SOP-001's CNP criteria, ATO does not require
multiple corroborating signals, because the cost of a missed takeover
compounds with every minute of continued access):

- Login from a device or IP address never previously associated with the account.
- A change to registered contact information (phone, email, mailing
  address) followed within 24 hours by a payment, transfer, or new payee addition.
- Multiple failed login attempts immediately followed by a successful
  login via password reset.
- A new payee or external transfer destination added and used within the same session.

## Procedure

1. **Immediate containment.** Unlike CNP fraud, do not wait for customer
   contact before acting. Place an immediate hold on outbound transfers
   and payments from the account. This is a deliberate asymmetry: the
   cost of a false-positive hold (customer inconvenience) is far lower
   than the cost of a confirmed takeover completing a transfer.
2. **Session and device audit.** Pull the full session log for the prior
   14 days: login timestamps, device fingerprints, IP geolocations, and
   any profile changes. Identify the earliest anomalous session.
3. **Out-of-band verification.** Contact the customer using the phone
   number on file *prior to* any recent profile change (if the phone
   number itself was changed, use the previous number from the account
   history). Never use contact information submitted during the
   suspicious session. See SOP-006.
4. **Remediation, if confirmed:**
   - Suspend account access and force a credential reset.
   - Reverse any outbound transfer that has not yet settled.
   - Restore any changed contact information to its prior verified state.
   - File a Suspicious Activity Report if the transfer amount or pattern
     meets the SOP-008 regulatory threshold.
5. **If verification is inconclusive:** maintain the transaction hold and
   escalate per the Tier 1 timeline in SOP-007. Do not restore full
   account access until the customer has been positively verified.

## Why ATO Cannot Be Resolved by the ML Model Alone

Phase 2/3 tooling scores individual transactions; account takeover is a
*sequence* of events (login anomaly, profile change, payment) where any
single transaction may look unremarkable in isolation -- a $150 charge at
a familiar merchant category can be either the account owner or an
attacker who has already studied the account's spending pattern. This is
why ATO investigation requires a session-level and history-level review,
not just the transaction-level risk score.

## Related SOPs

SOP-006 (customer verification), SOP-007 (escalation SLAs), SOP-008
(regulatory reporting).

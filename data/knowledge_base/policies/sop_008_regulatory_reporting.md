---
document_id: SOP-008
type: policy
category: regulatory
risk_level: critical
tags: [regulatory, sar, reg-e, compliance]
owner: Compliance
effective_date: 2026-01-05
related_sop_ids: [SOP-002, SOP-005]
---

# SOP-008: Regulatory Reporting Requirements

## Purpose

Summarizes the regulatory reporting obligations that fraud investigations
may trigger. This document is a operational reference for fraud analysts,
not a substitute for legal or compliance sign-off on any individual filing.

## Suspicious Activity Reports (SAR)

A SAR must be filed with the appropriate financial crimes authority when
an investigation confirms:

- Account takeover resulting in an attempted or completed unauthorized
  transfer, regardless of whether funds were recovered.
- A pattern of transactions consistent with money laundering (rapid
  movement of funds through the account with no clear legitimate purpose).
- Any fraud loss event, confirmed or attempted, exceeding the
  institution's SAR dollar threshold.

SAR filings must be completed within the regulatory filing window from
the date the suspicious activity was *identified*, not the date it
occurred. Analysts should flag SAR-eligible cases to Compliance
immediately upon confirmation, not at case closure.

## Regulation E (Electronic Fund Transfers)

Governs consumer rights and bank obligations for disputed electronic
transactions (see SOP-005 for the investigation procedure this supports):

- Provisional credit within 10 business days of the dispute being filed
  (extendable to 45 days with required customer notice).
- Written notice of the final determination, including the reason for
  denial if the dispute is denied.
- A customer's liability for unauthorized transactions is capped and
  time-sensitive based on how quickly the loss was reported -- confirm
  the reporting date, not just the transaction date, when assessing liability.

## Recordkeeping

All fraud case documentation (risk signals, investigation notes,
customer contact records, and final resolution) must be retained per the
institution's recordkeeping schedule. This is both a regulatory
requirement and the source data this system's case library and future
model retraining depend on -- a case closed without documented rationale
cannot later be audited, disputed, or used to improve detection.

## Escalation to Compliance

Any of the following must be escalated to Compliance directly, in
addition to normal fraud operations handling:

- SAR-eligible activity (see above).
- Any case where the customer alleges the bank's own error caused or
  contributed to the fraud loss.
- Any case involving elder financial exploitation indicators (unusual
  large transfers, third parties directing the account holder's actions).

## Related SOPs

SOP-002 (account takeover, the most common SAR trigger), SOP-005
(chargeback disputes, the Reg E procedural home).

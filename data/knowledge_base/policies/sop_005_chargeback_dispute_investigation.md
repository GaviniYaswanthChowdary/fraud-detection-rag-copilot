---
document_id: SOP-005
type: policy
category: regulatory
risk_level: medium
tags: [chargeback, dispute, reg-e, evidence]
owner: Disputes & Chargebacks
effective_date: 2026-01-05
related_sop_ids: [SOP-001, SOP-004, SOP-008]
---

# SOP-005: Chargeback Dispute Investigation Procedure

## Purpose

Governs how a customer-disputed transaction is investigated and how the
chargeback decision (approve, deny, or request more information) is
reached and documented.

## Regulatory Context

Consumer disputes on electronic fund transfers are subject to Regulation
E timelines: provisional credit must be issued within 10 business days of
a dispute being filed (extendable to 45 days with notice) while the
investigation is conducted, and a final determination must be
communicated to the customer within the investigation window. These
timelines are legal requirements, not internal targets -- see SOP-008 for
the full regulatory reporting obligations.

## Evidence Standards

A chargeback should be **approved** (funds returned to the customer) when
the preponderance of evidence supports non-recognition or unauthorized use:

- No prior transaction history at the merchant or merchant category.
- Device/IP geolocation inconsistent with the cardholder's known devices and location.
- A documented travel notification or itinerary contradicting the transaction location.
- The merchant cannot produce card-present verification (chip/PIN or signature) for a disputed in-person charge.

A chargeback should be **denied** when evidence supports the transaction
being authorized:

- Card-present chip verification matches the physical card at the point of sale.
- The cardholder's own device/IP was used for an online purchase.
- Prior account history shows a consistent pattern of purchases at the
  same merchant or merchant category.
- The dispute contradicts previously provided customer statements (e.g.,
  the customer confirmed travel to the region during an earlier, unrelated call).

## Procedure

1. **Gather transaction record**: authorization data, AVS/CVV match
   results, card-present verification method if applicable.
2. **Gather account context**: prior transaction history at this
   merchant/category, any related SOP-001/SOP-002/SOP-004 case notes for
   this account in the same time window.
3. **Gather customer statement**: the specific language used when the
   customer disputed the charge (spontaneous non-recognition carries more
   weight than a vague "I don't think I made all of these charges").
4. **Apply the evidence standards above** and document the specific
   evidence items that drove the decision -- "approved, no prior merchant
   history + non-matching device fingerprint" is sufficient documentation;
   "approved, customer disputed" is not.
5. **Provisional credit**: issue within the Reg E window regardless of
   the eventual determination, and reverse it only if the final
   determination is a denial, with written notice to the customer.

## Related SOPs

SOP-001 (CNP investigation), SOP-004 (travel false positives), SOP-008
(regulatory reporting).

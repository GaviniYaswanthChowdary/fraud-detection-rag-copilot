"""Generates the 50+ synthetic fraud investigation case documents.

Why generated rather than hand-written one-by-one
-----------------------------------------------------
50 individually hand-written case narratives would either take an
impractical amount of space or degenerate into copy-pasted filler. Instead,
each of the five case categories has 3-4 distinct narrative templates
(written as real investigative prose, not lorem-ipsum) that get filled with
randomized-but-plausible specifics (merchant, city, amount, analyst,
outcome) from a seeded RNG -- the same reproducibility principle as Phase
1's tabular data generator, applied to text. Every generated file is a
complete, readable document; nothing here is a placeholder.

The five case categories intentionally mirror Phase 1's ML fraud
archetypes (`card_not_present`, `account_takeover`, `velocity_burst`,
`travel_anomaly`) with one addition: `travel_false_positive`. A pure ML
feature ("far from home") can't distinguish real travel fraud from a
legitimate customer on vacation -- that judgment call is exactly what the
RAG copilot's case precedents and SOPs are for (see the false-negative
example logged by Phase 3's SHAP explainer), so the case library needs
both sides of that distinction represented.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import yaml

ANALYSTS = [
    "J. Alvarez", "M. Chen", "K. Okafor", "S. Patel", "R. Novak",
    "T. Whitfield", "D. Kowalski", "A. Reyes", "L. Bergström", "N. Haddad",
]

CUSTOMER_REGIONS = [
    "Columbus, OH", "Sacramento, CA", "Tampa, FL", "Providence, RI",
    "Boise, ID", "Madison, WI", "Chattanooga, TN", "Spokane, WA",
    "Albuquerque, NM", "Portland, ME", "Tucson, AZ", "Richmond, VA",
]

CNP_MERCHANTS = [
    ("CoinVault Exchange", "crypto_exchange"), ("NovaChain Digital Assets", "crypto_exchange"),
    ("BrightBuy Electronics", "electronics"), ("TechOutlet Direct", "electronics"),
    ("GiftHub Instant Codes", "gift_cards"), ("QuickCard Rewards", "gift_cards"),
    ("Aurelia Fine Jewelry", "jewelry"), ("Sterling & Vance Jewelers", "jewelry"),
    ("LuckyStreak Casino Online", "gambling"), ("BetHaven Sportsbook", "gambling"),
]

ATO_CHANNELS = ["mobile banking app", "online bill-pay portal", "phone banking IVR", "web account dashboard"]

VELOCITY_MERCHANTS = [
    ("GiftHub Instant Codes", "gift_cards"), ("QuickCard Rewards", "gift_cards"),
    ("CoinVault Exchange", "crypto_exchange"), ("NovaChain Digital Assets", "crypto_exchange"),
    ("MegaMart Online", "online_retail"), ("ShopFast Direct", "online_retail"),
]

TRAVEL_DESTINATIONS = [
    ("Kyiv, Ukraine", 8200), ("Lagos, Nigeria", 9400), ("Manila, Philippines", 12500),
    ("Bucharest, Romania", 7900), ("Jakarta, Indonesia", 15200), ("Ho Chi Minh City, Vietnam", 13600),
]

LEGIT_TRAVEL_DESTINATIONS = [
    ("Lisbon, Portugal", 5600), ("Cancún, Mexico", 1900), ("Vancouver, Canada", 2400),
    ("Barcelona, Spain", 5900), ("Auckland, New Zealand", 8200), ("Kyoto, Japan", 6100),
]

SOP_REFS = {
    "card_not_present": ["SOP-001", "SOP-007"],
    "account_takeover": ["SOP-002", "SOP-006", "SOP-007"],
    "velocity_burst": ["SOP-003", "SOP-007"],
    "travel_fraud": ["SOP-004", "SOP-005", "SOP-007"],
    "travel_false_positive": ["SOP-004", "SOP-006"],
}

BASE_DATE = date(2026, 2, 1)


@dataclass
class CaseSpec:
    document_id: str
    category: str
    risk_level: str
    outcome: str
    date_reported: date
    amount_usd: float
    merchant_name: str
    merchant_category: str
    customer_region: str
    transaction_region: str
    analyst: str
    tags: list[str]


def _rand_date(rng: random.Random) -> date:
    return BASE_DATE + timedelta(days=rng.randint(0, 119))


# ---------------------------------------------------------------------------
# Per-category spec builders
# ---------------------------------------------------------------------------

def _build_cnp_spec(rng: random.Random, seq: int) -> CaseSpec:
    merchant_name, merchant_category = rng.choice(CNP_MERCHANTS)
    outcome = rng.choices(
        ["confirmed_fraud", "chargeback_approved", "false_positive"],
        weights=[0.55, 0.30, 0.15],
    )[0]
    risk_level = "high" if outcome != "false_positive" else "medium"
    return CaseSpec(
        document_id=f"CASE-2026-{seq:04d}",
        category="card_not_present",
        risk_level=risk_level,
        outcome=outcome,
        date_reported=_rand_date(rng),
        amount_usd=round(rng.uniform(120, 2400), 2),
        merchant_name=merchant_name,
        merchant_category=merchant_category,
        customer_region=rng.choice(CUSTOMER_REGIONS),
        transaction_region="online (no ship-to address on file)",
        analyst=rng.choice(ANALYSTS),
        tags=["card-not-present", "cnp-fraud", merchant_category.replace("_", "-")],
    )


def _build_ato_spec(rng: random.Random, seq: int) -> CaseSpec:
    outcome = rng.choices(
        ["confirmed_fraud", "fraud_prevented", "under_investigation"],
        weights=[0.45, 0.40, 0.15],
    )[0]
    risk_level = "critical" if outcome == "confirmed_fraud" else "high"
    return CaseSpec(
        document_id=f"CASE-2026-{seq:04d}",
        category="account_takeover",
        risk_level=risk_level,
        outcome=outcome,
        date_reported=_rand_date(rng),
        amount_usd=round(rng.uniform(400, 6000), 2),
        merchant_name=rng.choice(ATO_CHANNELS),
        merchant_category="account_channel",
        customer_region=rng.choice(CUSTOMER_REGIONS),
        transaction_region=rng.choice(CUSTOMER_REGIONS),
        analyst=rng.choice(ANALYSTS),
        tags=["account-takeover", "ato", "credential-compromise"],
    )


def _build_velocity_spec(rng: random.Random, seq: int) -> CaseSpec:
    merchant_name, merchant_category = rng.choice(VELOCITY_MERCHANTS)
    outcome = rng.choices(
        ["fraud_prevented", "confirmed_fraud"],
        weights=[0.65, 0.35],
    )[0]
    risk_level = "high"
    n_attempts = rng.randint(8, 45)
    return CaseSpec(
        document_id=f"CASE-2026-{seq:04d}",
        category="velocity_burst",
        risk_level=risk_level,
        outcome=outcome,
        date_reported=_rand_date(rng),
        amount_usd=round(rng.uniform(1, 60) * n_attempts, 2),
        merchant_name=f"{merchant_name} ({n_attempts} attempts in <1hr)",
        merchant_category=merchant_category,
        customer_region=rng.choice(CUSTOMER_REGIONS),
        transaction_region="multiple online endpoints",
        analyst=rng.choice(ANALYSTS),
        tags=["velocity-burst", "card-testing", merchant_category.replace("_", "-")],
    )


def _build_travel_fraud_spec(rng: random.Random, seq: int) -> CaseSpec:
    destination, distance_km = rng.choice(TRAVEL_DESTINATIONS)
    outcome = rng.choices(
        ["confirmed_fraud", "chargeback_approved", "chargeback_denied"],
        weights=[0.5, 0.35, 0.15],
    )[0]
    risk_level = "critical" if outcome != "chargeback_denied" else "high"
    return CaseSpec(
        document_id=f"CASE-2026-{seq:04d}",
        category="travel_fraud",
        risk_level=risk_level,
        outcome=outcome,
        date_reported=_rand_date(rng),
        amount_usd=round(rng.uniform(200, 3200), 2),
        merchant_name=f"point-of-sale terminal, {destination}",
        merchant_category="in_person_pos",
        customer_region=rng.choice(CUSTOMER_REGIONS),
        transaction_region=f"{destination} (~{distance_km:,} km from home address)",
        analyst=rng.choice(ANALYSTS),
        tags=["travel-fraud", "impossible-travel", "international"],
    )


def _build_travel_false_positive_spec(rng: random.Random, seq: int) -> CaseSpec:
    destination, distance_km = rng.choice(LEGIT_TRAVEL_DESTINATIONS)
    outcome = rng.choices(
        ["false_positive", "under_investigation"],
        weights=[0.85, 0.15],
    )[0]
    return CaseSpec(
        document_id=f"CASE-2026-{seq:04d}",
        category="travel_false_positive",
        risk_level="low",
        outcome=outcome,
        date_reported=_rand_date(rng),
        amount_usd=round(rng.uniform(60, 900), 2),
        merchant_name=f"hotel or restaurant POS, {destination}",
        merchant_category="in_person_pos",
        customer_region=rng.choice(CUSTOMER_REGIONS),
        transaction_region=f"{destination} (~{distance_km:,} km from home address)",
        analyst=rng.choice(ANALYSTS),
        tags=["travel-false-positive", "legitimate-travel", "international"],
    )


CATEGORY_BUILDERS = {
    "card_not_present": _build_cnp_spec,
    "account_takeover": _build_ato_spec,
    "velocity_burst": _build_velocity_spec,
    "travel_fraud": _build_travel_fraud_spec,
    "travel_false_positive": _build_travel_false_positive_spec,
}

CATEGORY_COUNTS = {
    "card_not_present": 12,
    "account_takeover": 12,
    "velocity_burst": 10,
    "travel_fraud": 8,
    "travel_false_positive": 8,
}


# ---------------------------------------------------------------------------
# Narrative templates (multiple variants per category for readability variety)
# ---------------------------------------------------------------------------

def _cnp_narrative(spec: CaseSpec, rng: random.Random) -> tuple[str, str, str]:
    summary = (
        f"A card-not-present purchase of ${spec.amount_usd:,.2f} was placed at {spec.merchant_name} "
        f"({spec.merchant_category.replace('_', ' ')}) without the card being physically present. "
        f"The cardholder's account is based in {spec.customer_region}; no shipping address matching "
        "the cardholder's profile was associated with the order."
    )
    variants = [
        (
            f"The transaction was flagged for review after the fraud model returned an elevated "
            f"risk score driven primarily by merchant category and the absence of a card-present "
            f"signal. {spec.analyst} contacted the cardholder via the phone number on file; the "
            "cardholder did not recognize the merchant or the purchase."
        ),
        (
            f"Automated monitoring flagged the order for a delivery/settlement address that did not "
            f"match any address previously used on the account. {spec.analyst} reviewed the account's "
            "90-day transaction history and found no prior activity at this merchant or merchant category."
        ),
        (
            f"The purchase amount was significantly above the account's typical spend for this "
            f"merchant category. {spec.analyst} cross-referenced the device fingerprint against the "
            "account's known devices and found no match."
        ),
    ]
    investigation = rng.choice(variants)

    resolution_by_outcome = {
        "confirmed_fraud": (
            f"The cardholder confirmed the purchase was unauthorized. The card was blocked, a "
            f"replacement issued, and the transaction was submitted for reversal per {SOP_REFS['card_not_present'][0]}. "
            "A fraud case was opened and the merchant category was added to enhanced monitoring for this account."
        ),
        "chargeback_approved": (
            "The cardholder disputed the charge; documentation (no matching IP geolocation, no prior "
            "merchant history, cardholder statement of non-recognition) supported the dispute. The "
            f"chargeback was filed and approved per {SOP_REFS['card_not_present'][0]}."
        ),
        "false_positive": (
            "The cardholder confirmed making the purchase using a gift card or promotional code that "
            "did not match their usual spending pattern. The alert was closed as a false positive and "
            "the account's baseline spending profile was updated to reduce recurrence for similar purchases."
        ),
    }
    resolution = resolution_by_outcome[spec.outcome]
    return summary, investigation, resolution


def _ato_narrative(spec: CaseSpec, rng: random.Random) -> tuple[str, str, str]:
    summary = (
        f"Suspicious activity was detected on an account accessed via the {spec.merchant_name}, "
        f"resulting in an outbound transfer/payment attempt of ${spec.amount_usd:,.2f}. The account "
        f"holder is based in {spec.customer_region}."
    )
    variants = [
        (
            f"{spec.analyst} noted the session originated from a device and IP address never "
            "previously associated with the account, immediately followed by a change to the "
            "registered phone number and a large outbound payment -- a sequence consistent with "
            "credential-stuffing followed by account takeover."
        ),
        (
            f"{spec.analyst} identified that account login occurred at an unusual hour relative to "
            "the customer's typical usage pattern, with a new payee added to the account within "
            "minutes of login, before any transaction was attempted."
        ),
        (
            "Multiple failed login attempts preceded a successful login using a password reset link "
            f"sent to an email address that had been changed 48 hours earlier. {spec.analyst} flagged "
            "the sequence as a likely full account compromise rather than a single fraudulent transaction."
        ),
    ]
    investigation = rng.choice(variants)

    resolution_by_outcome = {
        "confirmed_fraud": (
            f"Customer verification via out-of-band callback (per {SOP_REFS['account_takeover'][1]}) confirmed "
            "the account holder did not initiate the session. Account access was suspended, credentials "
            "reset, the outbound payment was reversed where possible, and a SAR was filed per SOP-008."
        ),
        "fraud_prevented": (
            "The outbound payment was held for step-up verification before settlement. The customer "
            "could not complete out-of-band verification, confirming the takeover attempt. No funds "
            "left the account. Credentials were reset and the account was placed under enhanced monitoring."
        ),
        "under_investigation": (
            "Initial customer contact was inconclusive; the customer was traveling and could not "
            "immediately confirm the device used. The account remains under a temporary transaction "
            "hold pending a follow-up verification call within the SLA window defined in SOP-007."
        ),
    }
    resolution = resolution_by_outcome[spec.outcome]
    return summary, investigation, resolution


def _velocity_narrative(spec: CaseSpec, rng: random.Random) -> tuple[str, str, str]:
    summary = (
        f"A burst of transactions totaling ${spec.amount_usd:,.2f} was submitted against the account "
        f"in a short window at {spec.merchant_name}. Transactions originated from {spec.transaction_region}."
    )
    variants = [
        (
            f"{spec.analyst} identified the pattern as consistent with automated card testing: many "
            "small-value authorizations submitted in rapid succession, most declined, with the few "
            "approved authorizations immediately followed by a larger purchase attempt."
        ),
        (
            f"{spec.analyst} observed the transaction amounts increasing incrementally across the "
            "burst, consistent with an automated script probing the account's available balance "
            "and per-transaction limits before attempting a maximum-value withdrawal."
        ),
        (
            "Velocity thresholds configured for this merchant category triggered an automatic soft "
            f"block after the transaction count exceeded the SOP-003 threshold within a rolling "
            f"one-hour window. {spec.analyst} reviewed the block before it was upheld."
        ),
    ]
    investigation = rng.choice(variants)

    resolution_by_outcome = {
        "fraud_prevented": (
            f"The card was auto-blocked per {SOP_REFS['velocity_burst'][0]} after the velocity "
            "threshold was exceeded. No further authorizations were approved. A replacement card was "
            "issued and the cardholder was notified proactively."
        ),
        "confirmed_fraud": (
            "Several authorizations in the burst settled before the velocity block engaged. The "
            "cardholder confirmed none of the transactions were authorized. Settled transactions were "
            f"submitted for reversal per {SOP_REFS['velocity_burst'][0]}, and the card was reissued."
        ),
    }
    resolution = resolution_by_outcome[spec.outcome]
    return summary, investigation, resolution


def _travel_fraud_narrative(spec: CaseSpec, rng: random.Random) -> tuple[str, str, str]:
    summary = (
        f"A transaction of ${spec.amount_usd:,.2f} was authorized at {spec.merchant_name}, in "
        f"{spec.transaction_region}. The cardholder's home address and prior transaction history "
        f"are both based in {spec.customer_region}, with no travel notification on file."
    )
    variants = [
        (
            f"{spec.analyst} calculated that the time elapsed since the cardholder's previous "
            "transaction was insufficient for physical travel to the authorization location, "
            "meeting the SOP-004 'impossible travel' criteria."
        ),
        (
            f"{spec.analyst} confirmed no travel notification, no recent card-present transaction "
            "along a plausible travel route, and no prior account history in the region -- three "
            "independent signals consistent with a cloned or stolen physical card used abroad."
        ),
    ]
    investigation = rng.choice(variants)

    resolution_by_outcome = {
        "confirmed_fraud": (
            "The cardholder confirmed the card never left their possession and had not traveled. "
            f"The card was blocked immediately and the transaction reversed per {SOP_REFS['travel_fraud'][0]} "
            f"and {SOP_REFS['travel_fraud'][1]}."
        ),
        "chargeback_approved": (
            "The cardholder disputed the charge and provided a passport/travel record confirming "
            f"they were in {spec.customer_region}, not the transaction location, at the time of "
            f"authorization. The chargeback was approved per {SOP_REFS['travel_fraud'][1]}."
        ),
        "chargeback_denied": (
            "Investigation found the cardholder had, in fact, traveled to the region shortly before "
            "the transaction but had not updated their travel notification. Card-present chip "
            "verification at the point of sale matched the physical card. The dispute was denied."
        ),
    }
    resolution = resolution_by_outcome[spec.outcome]
    return summary, investigation, resolution


def _travel_false_positive_narrative(spec: CaseSpec, rng: random.Random) -> tuple[str, str, str]:
    summary = (
        f"A transaction of ${spec.amount_usd:,.2f} was authorized at {spec.merchant_name}, in "
        f"{spec.transaction_region}, and was automatically flagged for review due to the distance "
        f"from the cardholder's home address in {spec.customer_region}."
    )
    variants = [
        (
            f"{spec.analyst} found a matching travel notification filed by the cardholder three days "
            "before departure, covering the transaction date and destination country."
        ),
        (
            "The transaction was preceded by an airline purchase and a hotel pre-authorization on the "
            f"same card several days earlier, forming a plausible travel itinerary. {spec.analyst} "
            "treated this transaction history as sufficient context without requiring direct customer contact."
        ),
        (
            f"{spec.analyst} reached the cardholder directly, who confirmed they were on vacation and "
            "recognized the merchant. The cardholder had not filed a travel notification but had no "
            "difficulty verifying the transaction."
        ),
    ]
    investigation = rng.choice(variants)

    resolution_by_outcome = {
        "false_positive": (
            f"The alert was closed as a false positive per {SOP_REFS['travel_false_positive'][0]}. "
            "No card action was taken. The account was flagged with a temporary travel context so "
            "similar transactions in the same region over the following two weeks bypass the distance-based rule."
        ),
        "under_investigation": (
            "The cardholder could not be reached within the standard SLA window. The transaction "
            "remains pending manual review; no chargeback or card action has been taken while "
            "outreach continues per SOP-007's escalation timeline."
        ),
    }
    resolution = resolution_by_outcome[spec.outcome]
    return summary, investigation, resolution


NARRATIVE_BUILDERS = {
    "card_not_present": _cnp_narrative,
    "account_takeover": _ato_narrative,
    "velocity_burst": _velocity_narrative,
    "travel_fraud": _travel_fraud_narrative,
    "travel_false_positive": _travel_false_positive_narrative,
}

CATEGORY_TITLES = {
    "card_not_present": "Card-Not-Present Transaction",
    "account_takeover": "Account Takeover",
    "velocity_burst": "Velocity Burst / Card Testing",
    "travel_fraud": "Cross-Border Travel Fraud",
    "travel_false_positive": "Travel-Related False Positive",
}


def render_case_document(spec: CaseSpec, summary: str, investigation: str, resolution: str) -> str:
    frontmatter = {
        "document_id": spec.document_id,
        "type": "case",
        "category": spec.category,
        "risk_level": spec.risk_level,
        "outcome": spec.outcome,
        "date_reported": spec.date_reported.isoformat(),
        "amount_usd": spec.amount_usd,
        "merchant_category": spec.merchant_category,
        "customer_region": spec.customer_region,
        "transaction_region": spec.transaction_region,
        "analyst": spec.analyst,
        "related_sop_ids": SOP_REFS[spec.category],
        "tags": spec.tags,
    }
    yaml_block = yaml.safe_dump(frontmatter, sort_keys=False, default_flow_style=False)
    title = f"{spec.document_id}: {CATEGORY_TITLES[spec.category]}"

    body = f"""---
{yaml_block}---

# {title}

## Summary

{summary}

## Transaction Details

| Field | Value |
|---|---|
| Date reported | {spec.date_reported.isoformat()} |
| Amount (USD) | ${spec.amount_usd:,.2f} |
| Merchant / channel | {spec.merchant_name} |
| Customer region | {spec.customer_region} |
| Transaction region | {spec.transaction_region} |
| Assigned analyst | {spec.analyst} |
| Related SOPs | {", ".join(SOP_REFS[spec.category])} |

## Investigation Notes

{investigation}

## Resolution

{resolution}

## Outcome

**{spec.outcome.replace("_", " ").title()}** (risk level: {spec.risk_level})
"""
    return body


def generate_case_files(output_dir: Path, seed: int = 42) -> list[Path]:
    """Generate all case documents deterministically and write them to output_dir."""
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    written_paths = []
    seq = 1
    for category, count in CATEGORY_COUNTS.items():
        builder = CATEGORY_BUILDERS[category]
        narrative_builder = NARRATIVE_BUILDERS[category]
        for _ in range(count):
            spec = builder(rng, seq)
            summary, investigation, resolution = narrative_builder(spec, rng)
            content = render_case_document(spec, summary, investigation, resolution)

            filename = f"{spec.document_id.lower()}_{category}.md"
            path = output_dir / filename
            path.write_text(content, encoding="utf-8")
            written_paths.append(path)
            seq += 1

    return written_paths

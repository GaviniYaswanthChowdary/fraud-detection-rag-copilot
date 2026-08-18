"""Adapts an API `TransactionIn` payload into the one-row feature
DataFrame the Phase 2 model pipeline (`features.prepare_feature_frame`)
expects, and assigns an alert severity tier when a prediction crosses the
alerting threshold.
"""

from __future__ import annotations

import pandas as pd

from backend.app.api.schemas import TransactionIn
from backend.app.ml.data_generator import HIGH_RISK_MERCHANTS


def build_feature_row(payload: TransactionIn) -> pd.DataFrame:
    ts = payload.timestamp
    row = {
        "amount": payload.amount,
        "merchant_category": payload.merchant_category,
        "is_high_risk_merchant": payload.merchant_category in HIGH_RISK_MERCHANTS,
        "card_present": payload.card_present,
        "distance_from_home_km": payload.distance_from_home_km,
        "distance_from_last_txn_km": payload.distance_from_last_txn_km,
        "hour_of_day": ts.hour,
        "day_of_week": ts.weekday(),
        "is_weekend": ts.weekday() >= 5,
        "is_foreign_country": payload.is_foreign_country,
        "num_txn_last_1h": payload.num_txn_last_1h,
        "num_txn_last_24h": payload.num_txn_last_24h,
        "account_age_days": payload.account_age_days,
        "avg_txn_amount_30d": payload.avg_txn_amount_30d,
        "ratio_to_avg_amount": payload.amount / payload.avg_txn_amount_30d,
    }
    return pd.DataFrame([row])


def assign_severity_tier(amount: float) -> str:
    """Simplified SOP-007 dollar-band heuristic (Tier 1 >= $5,000 critical,
    Tier 2 >= $500 high, else medium). Real SOP-007 tier assignment also
    depends on alert category/context (e.g. confirmed ATO is always Tier 1
    regardless of amount) -- this covers only the amount-driven portion
    that's automatable at inference time; a human analyst applies the rest.
    """
    if amount >= 5000:
        return "critical"
    if amount >= 500:
        return "high"
    return "medium"

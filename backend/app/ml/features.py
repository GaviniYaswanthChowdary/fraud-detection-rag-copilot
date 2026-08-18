"""Feature engineering shared by every Phase 2 model.

Both the baseline (logistic regression) and the ensemble (XGBoost) model
consume the same encoded feature matrix. This keeps the two models directly
comparable -- any performance gap reflects the algorithm, not different
inputs -- at a small cost to XGBoost (which could otherwise use native
categorical splits instead of one-hot columns).

`account_id` is deliberately excluded (see `preprocessing.ID_COLUMNS`): it's
a random index with no ordinal meaning, and a model trained to key off of
specific account IDs would not generalize to the new accounts that show up
in val/test or in production.
"""

from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CATEGORICAL_COLUMNS = ["merchant_category"]
BOOLEAN_COLUMNS = ["is_high_risk_merchant", "card_present", "is_weekend", "is_foreign_country"]
NUMERIC_COLUMNS = [
    "amount",
    "distance_from_home_km",
    "distance_from_last_txn_km",
    "hour_of_day",
    "day_of_week",
    "num_txn_last_1h",
    "num_txn_last_24h",
    "account_age_days",
    "avg_txn_amount_30d",
    "ratio_to_avg_amount",
]

FEATURE_COLUMNS = CATEGORICAL_COLUMNS + NUMERIC_COLUMNS + BOOLEAN_COLUMNS


def build_preprocessor() -> ColumnTransformer:
    """One-hot encode categoricals, standardize numerics, pass booleans through as 0/1."""
    return ColumnTransformer(
        transformers=[
            ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_COLUMNS),
            ("numeric", StandardScaler(), NUMERIC_COLUMNS),
            ("boolean", "passthrough", BOOLEAN_COLUMNS),
        ]
    )


def prepare_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Select and type-normalize the model-safe columns.

    Raises if a required feature column is missing, so a schema drift in
    the upstream data generator/preprocessing fails loudly here instead of
    silently producing a degenerate feature matrix.
    """
    missing = set(FEATURE_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing expected feature columns: {sorted(missing)}")

    out = df[FEATURE_COLUMNS].copy()
    for col in BOOLEAN_COLUMNS:
        out[col] = out[col].astype(int)
    out["merchant_category"] = out["merchant_category"].astype(str)
    return out

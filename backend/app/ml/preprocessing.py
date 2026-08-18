"""Loading, time-based splitting, and imbalance/EDA analysis for the fraud dataset.

Design choices
--------------
- **Chronological split, not random stratified split.** Fraud detection is a
  live, drifting problem -- a model must generalize to transactions that
  happen *after* it was trained. A random stratified split lets future
  information leak into training (e.g. an account's later fraud pattern
  leaking into an earlier row via shared account-level features) and
  overstates offline performance relative to production. We instead sort by
  `timestamp` and cut chronologically into train/val/test.
- **Imbalance is measured, not fixed, in Phase 1.** Resampling / class
  weighting is a modeling decision that belongs in Phase 2 next to the
  algorithm that will consume it. This module's job is to make the
  imbalance and its consequences legible before any model is trained.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd

# Columns that exist purely for EDA / RAG linkage and must never be fed to a
# model, since `fraud_type` is only known once a transaction is already
# labeled fraud (a Phase 2 concern, documented here so it isn't rediscovered
# the hard way via a suspiciously perfect PR-AUC).
LEAKAGE_COLUMNS = ["fraud_type"]

ID_COLUMNS = ["transaction_id", "timestamp", "account_id"]

TARGET_COLUMN = "is_fraud"


@dataclass
class SplitSizes:
    train: int
    val: int
    test: int

    @property
    def total(self) -> int:
        return self.train + self.val + self.test


def load_raw_data(path: Path) -> pd.DataFrame:
    """Load the raw generated transactions parquet file."""
    if not path.exists():
        raise FileNotFoundError(
            f"No raw data found at {path}. Run `python scripts/generate_data.py` first."
        )
    df = pd.read_parquet(path)
    return _clean(df)


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    """Defensive cleaning: dedupe, drop impossible values, enforce dtypes."""
    df = df.drop_duplicates(subset="transaction_id").copy()
    df = df[df["amount"] > 0]
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)

    n_null = df.isnull().sum().sum()
    if n_null:
        raise ValueError(f"Unexpected {n_null} null values in raw data after cleaning")

    return df


def time_based_split(
    df: pd.DataFrame,
    train_frac: float = 0.70,
    val_frac: float = 0.15,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split chronologically so val/test simulate "future" transactions.

    Assumes `df` is already sorted by timestamp (as returned by `_clean`).
    """
    if not (0.0 < train_frac < 1.0) or not (0.0 < val_frac < 1.0):
        raise ValueError("train_frac and val_frac must be in (0, 1)")
    if train_frac + val_frac >= 1.0:
        raise ValueError("train_frac + val_frac must be < 1.0")

    n = len(df)
    train_end = int(n * train_frac)
    val_end = train_end + int(n * val_frac)

    train_df = df.iloc[:train_end].reset_index(drop=True)
    val_df = df.iloc[train_end:val_end].reset_index(drop=True)
    test_df = df.iloc[val_end:].reset_index(drop=True)

    _assert_no_time_leakage(train_df, val_df, test_df)
    return train_df, val_df, test_df


def _assert_no_time_leakage(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame) -> None:
    if not train_df.empty and not val_df.empty:
        assert train_df["timestamp"].max() <= val_df["timestamp"].min(), "train/val time leakage"
    if not val_df.empty and not test_df.empty:
        assert val_df["timestamp"].max() <= test_df["timestamp"].min(), "val/test time leakage"


def analyze_class_imbalance(df: pd.DataFrame, target_col: str = TARGET_COLUMN) -> dict:
    """Quantify class imbalance and its practical consequences.

    Returns metrics that motivate the Phase 2 modeling strategy:
    - why accuracy is a useless metric here (`majority_class_accuracy`)
    - the odds a random guess is right (`imbalance_ratio`)
    - how skewed a naive train/test split could get on tiny slices
      (`fraud_count` — small enough that stratification/consistency matters)
    """
    n = len(df)
    n_fraud = int(df[target_col].sum())
    n_legit = n - n_fraud
    fraud_rate = n_fraud / n if n else 0.0

    return {
        "n_transactions": n,
        "n_fraud": n_fraud,
        "n_legit": n_legit,
        "fraud_rate": round(fraud_rate, 6),
        "imbalance_ratio_legit_to_fraud": round(n_legit / n_fraud, 2) if n_fraud else None,
        "majority_class_accuracy": round(1 - fraud_rate, 6),
    }


def analyze_fraud_types(df: pd.DataFrame) -> dict:
    """Breakdown of fraud transactions by archetype (`fraud_type`)."""
    fraud_df = df[df[TARGET_COLUMN] == 1]
    if fraud_df.empty:
        return {}
    counts = fraud_df["fraud_type"].value_counts()
    return {str(k): int(v) for k, v in counts.items() if v > 0}


def numeric_feature_summary(df: pd.DataFrame) -> dict:
    """Per-feature mean/median comparison between fraud and legit rows.

    A large gap between the fraud-mean and legit-mean for a feature is a
    signal that feature will matter to the Phase 2 model and should show up
    in Phase 3's SHAP attributions.
    """
    numeric_cols = [
        "amount",
        "distance_from_home_km",
        "distance_from_last_txn_km",
        "num_txn_last_1h",
        "num_txn_last_24h",
        "account_age_days",
        "ratio_to_avg_amount",
    ]
    summary = {}
    for col in numeric_cols:
        if col not in df.columns:
            continue
        fraud_vals = df.loc[df[TARGET_COLUMN] == 1, col]
        legit_vals = df.loc[df[TARGET_COLUMN] == 0, col]
        summary[col] = {
            "legit_mean": round(float(legit_vals.mean()), 4),
            "fraud_mean": round(float(fraud_vals.mean()), 4),
            "legit_median": round(float(legit_vals.median()), 4),
            "fraud_median": round(float(fraud_vals.median()), 4),
        }
    return summary


def build_eda_report(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
) -> dict:
    """Assemble the full EDA/imbalance report written by scripts/run_eda.py."""
    split_sizes = SplitSizes(train=len(train_df), val=len(val_df), test=len(test_df))
    return {
        "split_sizes": {**asdict(split_sizes), "total": split_sizes.total},
        "overall_imbalance": analyze_class_imbalance(pd.concat([train_df, val_df, test_df])),
        "train_imbalance": analyze_class_imbalance(train_df),
        "val_imbalance": analyze_class_imbalance(val_df),
        "test_imbalance": analyze_class_imbalance(test_df),
        "fraud_type_breakdown": analyze_fraud_types(pd.concat([train_df, val_df, test_df])),
        "numeric_feature_summary": numeric_feature_summary(pd.concat([train_df, val_df, test_df])),
        "time_ranges": {
            "train": [str(train_df["timestamp"].min()), str(train_df["timestamp"].max())] if not train_df.empty else None,
            "val": [str(val_df["timestamp"].min()), str(val_df["timestamp"].max())] if not val_df.empty else None,
            "test": [str(test_df["timestamp"].min()), str(test_df["timestamp"].max())] if not test_df.empty else None,
        },
    }


def save_splits(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
    train_path: Path,
    val_path: Path,
    test_path: Path,
) -> None:
    for path in (train_path, val_path, test_path):
        path.parent.mkdir(parents=True, exist_ok=True)
    train_df.to_parquet(train_path, index=False)
    val_df.to_parquet(val_path, index=False)
    test_df.to_parquet(test_path, index=False)


def save_eda_report(report: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)


def load_split(path: Path) -> pd.DataFrame:
    """Load one of the already-cleaned/split parquet files written by generate_data.py."""
    if not path.exists():
        raise FileNotFoundError(f"No split found at {path}. Run `python scripts/generate_data.py` first.")
    return pd.read_parquet(path)


def get_model_feature_columns(df: pd.DataFrame) -> list[str]:
    """Columns safe to feed into a Phase 2 model (excludes IDs, target, leakage cols)."""
    excluded = set(ID_COLUMNS) | set(LEAKAGE_COLUMNS) | {TARGET_COLUMN}
    return [c for c in df.columns if c not in excluded]

"""Synthetic credit-card transaction generator for FinGuard AI.

Why synthetic (and why NOT the classic Kaggle "creditcard.csv")
-----------------------------------------------------------------
The well-known Kaggle credit-card-fraud dataset anonymizes every feature
behind a PCA transform (`V1`...`V28`), which makes it useless for teaching:
you cannot explain a SHAP value for "V14" to a fraud analyst, and you cannot
link a transaction to a human-readable RAG case ("card-not-present",
"impossible travel") if the features themselves are opaque.

Instead, this generator produces transactions with interpretable,
domain-realistic features (amount, merchant category, geolocation deltas,
velocity counters, channel) drawn from distributions that differ between
legitimate behavior and four named fraud archetypes:

  - card_not_present : online/phone purchases with no chip/PIN, often at
                        higher-risk merchant categories (electronics,
                        gift cards, crypto).
  - account_takeover  : sudden behavior change on an established account
                        (new device/channel, amount far above the
                        account's historical average).
  - velocity_burst    : many transactions in a very short window (card
                        testing / rapid cash-out).
  - travel_anomaly    : transaction far from home and/or an implausible
                        distance/time jump from the previous transaction.

Each fraud row carries a `fraud_type` column. This is metadata for EDA and
for Phase 4's RAG case linkage -- it must NOT be used as a model input
(Phase 2), since it would leak the label.

Class imbalance is deliberately extreme (~0.17% fraud by default) to mirror
real card-network fraud rates and to motivate the PR-AUC-focused evaluation
strategy used in Phase 2.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

MERCHANT_CATEGORIES = [
    "grocery",
    "restaurant",
    "gas_station",
    "utilities",
    "pharmacy",
    "electronics",
    "online_retail",
    "travel",
    "jewelry",
    "gift_cards",
    "crypto_exchange",
    "gambling",
]

# Categories fraudsters disproportionately favor (liquidity / resale value /
# poor chargeback recourse for the merchant).
HIGH_RISK_MERCHANTS = {"electronics", "gift_cards", "crypto_exchange", "gambling", "jewelry"}

FRAUD_TYPES = ["card_not_present", "account_takeover", "velocity_burst", "travel_anomaly"]

# Relative weight of each fraud archetype among all fraudulent transactions.
FRAUD_TYPE_WEIGHTS = {
    "card_not_present": 0.40,
    "account_takeover": 0.20,
    "velocity_burst": 0.25,
    "travel_anomaly": 0.15,
}


@dataclass
class GenerationConfig:
    n_transactions: int = 250_000
    fraud_rate: float = 0.0017
    n_accounts: int = 20_000
    window_days: int = 90
    seed: int = 42
    fraud_type_weights: dict[str, float] = field(default_factory=lambda: dict(FRAUD_TYPE_WEIGHTS))

    def __post_init__(self) -> None:
        if self.n_transactions <= 0:
            raise ValueError("n_transactions must be positive")
        if not (0.0 < self.fraud_rate < 1.0):
            raise ValueError("fraud_rate must be in (0, 1)")
        if self.n_accounts <= 0:
            raise ValueError("n_accounts must be positive")
        total_weight = sum(self.fraud_type_weights.values())
        if not np.isclose(total_weight, 1.0):
            raise ValueError(f"fraud_type_weights must sum to 1.0, got {total_weight}")


class FraudDataGenerator:
    """Generates a labeled, imbalanced synthetic transaction dataset."""

    def __init__(self, config: GenerationConfig | None = None):
        self.config = config or GenerationConfig()
        self._rng = np.random.default_rng(self.config.seed)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def generate(self) -> pd.DataFrame:
        cfg = self.config
        n_fraud = max(1, round(cfg.n_transactions * cfg.fraud_rate))
        n_legit = cfg.n_transactions - n_fraud

        account_age_days = self._rng.integers(1, 3650, size=cfg.n_accounts)
        account_avg_amount = np.round(
            np.clip(self._rng.lognormal(mean=3.8, sigma=0.6, size=cfg.n_accounts), 5, 2000), 2
        )

        legit_df = self._generate_legit(n_legit, account_age_days, account_avg_amount)
        fraud_df = self._generate_fraud(n_fraud, account_age_days, account_avg_amount)

        df = pd.concat([legit_df, fraud_df], ignore_index=True)
        df = self._assign_timestamps(df)
        df = self._finalize(df)
        return df

    # ------------------------------------------------------------------
    # Legitimate transactions
    # ------------------------------------------------------------------
    def _generate_legit(
        self,
        n: int,
        account_age_days: np.ndarray,
        account_avg_amount: np.ndarray,
    ) -> pd.DataFrame:
        rng = self._rng
        acc_idx = rng.integers(0, len(account_age_days), size=n)

        amount = np.round(np.clip(rng.lognormal(mean=3.4, sigma=0.9, size=n), 1, 5000), 2)
        merchant_category = rng.choice(
            MERCHANT_CATEGORIES,
            size=n,
            p=self._legit_merchant_probs(),
        )
        card_present = rng.random(n) < 0.82
        distance_from_home_km = np.round(np.clip(rng.exponential(scale=8, size=n), 0, 500), 2)
        distance_from_last_txn_km = np.round(np.clip(rng.exponential(scale=5, size=n), 0, 400), 2)
        num_txn_last_1h = rng.poisson(lam=0.15, size=n)
        num_txn_last_24h = rng.poisson(lam=2.5, size=n)
        is_foreign_country = rng.random(n) < 0.03

        return pd.DataFrame(
            {
                "account_id": acc_idx,
                "amount": amount,
                "merchant_category": merchant_category,
                "card_present": card_present,
                "distance_from_home_km": distance_from_home_km,
                "distance_from_last_txn_km": distance_from_last_txn_km,
                "num_txn_last_1h": num_txn_last_1h,
                "num_txn_last_24h": num_txn_last_24h,
                "is_foreign_country": is_foreign_country,
                "account_age_days": account_age_days[acc_idx],
                "avg_txn_amount_30d": account_avg_amount[acc_idx],
                "is_fraud": 0,
                "fraud_type": "none",
            }
        )

    def _legit_merchant_probs(self) -> np.ndarray:
        # Legit spend skews toward everyday categories.
        weights = {
            "grocery": 0.22,
            "restaurant": 0.18,
            "gas_station": 0.14,
            "utilities": 0.10,
            "pharmacy": 0.08,
            "electronics": 0.06,
            "online_retail": 0.12,
            "travel": 0.04,
            "jewelry": 0.02,
            "gift_cards": 0.02,
            "crypto_exchange": 0.01,
            "gambling": 0.01,
        }
        return np.array([weights[c] for c in MERCHANT_CATEGORIES])

    # ------------------------------------------------------------------
    # Fraudulent transactions
    # ------------------------------------------------------------------
    def _generate_fraud(
        self,
        n: int,
        account_age_days: np.ndarray,
        account_avg_amount: np.ndarray,
    ) -> pd.DataFrame:
        rng = self._rng
        cfg = self.config
        types = rng.choice(
            list(cfg.fraud_type_weights.keys()),
            size=n,
            p=list(cfg.fraud_type_weights.values()),
        )

        frames = []
        for fraud_type in FRAUD_TYPES:
            mask_n = int((types == fraud_type).sum())
            if mask_n == 0:
                continue
            acc_idx = rng.integers(0, len(account_age_days), size=mask_n)
            generator = getattr(self, f"_generate_{fraud_type}")
            sub_df = generator(mask_n, acc_idx, account_age_days, account_avg_amount)
            sub_df["account_id"] = acc_idx
            sub_df["account_age_days"] = account_age_days[acc_idx]
            sub_df["avg_txn_amount_30d"] = account_avg_amount[acc_idx]
            sub_df["is_fraud"] = 1
            sub_df["fraud_type"] = fraud_type
            frames.append(sub_df)

        return pd.concat(frames, ignore_index=True)

    def _generate_card_not_present(self, n, acc_idx, account_age_days, account_avg_amount) -> pd.DataFrame:
        rng = self._rng
        base_amount = account_avg_amount[acc_idx]
        amount = np.round(np.clip(base_amount * rng.uniform(1.5, 6.0, size=n), 10, 8000), 2)
        merchant_category = rng.choice(
            list(HIGH_RISK_MERCHANTS), size=n, p=[0.30, 0.25, 0.20, 0.10, 0.15]
        )
        return pd.DataFrame(
            {
                "amount": amount,
                "merchant_category": merchant_category,
                "card_present": np.zeros(n, dtype=bool),
                "distance_from_home_km": np.round(rng.exponential(scale=30, size=n), 2),
                "distance_from_last_txn_km": np.round(rng.exponential(scale=20, size=n), 2),
                "num_txn_last_1h": rng.poisson(lam=0.4, size=n),
                "num_txn_last_24h": rng.poisson(lam=3.0, size=n),
                "is_foreign_country": rng.random(n) < 0.15,
            }
        )

    def _generate_account_takeover(self, n, acc_idx, account_age_days, account_avg_amount) -> pd.DataFrame:
        rng = self._rng
        base_amount = account_avg_amount[acc_idx]
        amount = np.round(np.clip(base_amount * rng.uniform(3.0, 12.0, size=n), 20, 15000), 2)
        merchant_category = rng.choice(MERCHANT_CATEGORIES, size=n)
        return pd.DataFrame(
            {
                "amount": amount,
                "merchant_category": merchant_category,
                "card_present": rng.random(n) < 0.10,
                "distance_from_home_km": np.round(rng.exponential(scale=50, size=n), 2),
                "distance_from_last_txn_km": np.round(rng.exponential(scale=40, size=n), 2),
                "num_txn_last_1h": rng.poisson(lam=0.3, size=n),
                "num_txn_last_24h": rng.poisson(lam=1.5, size=n),
                "is_foreign_country": rng.random(n) < 0.20,
            }
        )

    def _generate_velocity_burst(self, n, acc_idx, account_age_days, account_avg_amount) -> pd.DataFrame:
        rng = self._rng
        base_amount = account_avg_amount[acc_idx]
        # Card testing: many small transactions, or rapid cash-out: many mid-size ones.
        amount = np.round(np.clip(base_amount * rng.uniform(0.05, 0.8, size=n), 1, 500), 2)
        merchant_category = rng.choice(
            ["online_retail", "gift_cards", "crypto_exchange"], size=n, p=[0.5, 0.3, 0.2]
        )
        return pd.DataFrame(
            {
                "amount": amount,
                "merchant_category": merchant_category,
                "card_present": np.zeros(n, dtype=bool),
                "distance_from_home_km": np.round(rng.exponential(scale=10, size=n), 2),
                "distance_from_last_txn_km": np.round(rng.exponential(scale=2, size=n), 2),
                "num_txn_last_1h": rng.integers(5, 40, size=n),
                "num_txn_last_24h": rng.integers(15, 100, size=n),
                "is_foreign_country": rng.random(n) < 0.10,
            }
        )

    def _generate_travel_anomaly(self, n, acc_idx, account_age_days, account_avg_amount) -> pd.DataFrame:
        rng = self._rng
        base_amount = account_avg_amount[acc_idx]
        amount = np.round(np.clip(base_amount * rng.uniform(1.0, 4.0, size=n), 10, 6000), 2)
        merchant_category = rng.choice(MERCHANT_CATEGORIES, size=n)
        return pd.DataFrame(
            {
                "amount": amount,
                "merchant_category": merchant_category,
                "card_present": rng.random(n) < 0.55,
                "distance_from_home_km": np.round(rng.uniform(500, 9000, size=n), 2),
                "distance_from_last_txn_km": np.round(rng.uniform(400, 9000, size=n), 2),
                "num_txn_last_1h": rng.poisson(lam=0.5, size=n),
                "num_txn_last_24h": rng.poisson(lam=2.0, size=n),
                "is_foreign_country": rng.random(n) < 0.85,
            }
        )

    # ------------------------------------------------------------------
    # Post-processing shared by both classes
    # ------------------------------------------------------------------
    def _assign_timestamps(self, df: pd.DataFrame) -> pd.DataFrame:
        rng = self._rng
        cfg = self.config
        end = datetime(2026, 6, 1)
        start = end - timedelta(days=cfg.window_days)
        span_seconds = int((end - start).total_seconds())

        offsets = rng.integers(0, span_seconds, size=len(df))
        timestamps = [start + timedelta(seconds=int(o)) for o in offsets]
        df["timestamp"] = pd.to_datetime(timestamps)
        return df

    def _finalize(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.sort_values("timestamp").reset_index(drop=True)
        df.insert(0, "transaction_id", [f"txn_{i:08d}" for i in range(len(df))])

        df["hour_of_day"] = df["timestamp"].dt.hour
        df["day_of_week"] = df["timestamp"].dt.dayofweek
        df["is_weekend"] = df["day_of_week"].isin([5, 6])

        df["ratio_to_avg_amount"] = np.round(df["amount"] / df["avg_txn_amount_30d"].clip(lower=1e-3), 4)

        df["card_present"] = df["card_present"].astype(bool)
        df["is_foreign_country"] = df["is_foreign_country"].astype(bool)
        df["is_weekend"] = df["is_weekend"].astype(bool)
        df["is_high_risk_merchant"] = df["merchant_category"].isin(HIGH_RISK_MERCHANTS)
        df["merchant_category"] = df["merchant_category"].astype("category")
        df["fraud_type"] = df["fraud_type"].astype("category")
        df["is_fraud"] = df["is_fraud"].astype(int)

        column_order = [
            "transaction_id",
            "timestamp",
            "account_id",
            "amount",
            "merchant_category",
            "is_high_risk_merchant",
            "card_present",
            "distance_from_home_km",
            "distance_from_last_txn_km",
            "hour_of_day",
            "day_of_week",
            "is_weekend",
            "is_foreign_country",
            "num_txn_last_1h",
            "num_txn_last_24h",
            "account_age_days",
            "avg_txn_amount_30d",
            "ratio_to_avg_amount",
            "fraud_type",
            "is_fraud",
        ]
        return df[column_order]


def generate_dataset(
    n_transactions: int = 250_000,
    fraud_rate: float = 0.0017,
    seed: int = 42,
) -> pd.DataFrame:
    """Convenience wrapper used by scripts/generate_data.py and tests."""
    config = GenerationConfig(n_transactions=n_transactions, fraud_rate=fraud_rate, seed=seed)
    return FraudDataGenerator(config).generate()

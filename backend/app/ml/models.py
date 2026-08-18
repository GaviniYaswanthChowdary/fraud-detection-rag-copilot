"""Model definitions for Phase 2.

Two models are trained on identical features so their PR-AUC is directly
comparable:

- **Baseline**: cost-sensitive logistic regression (`class_weight="balanced"`).
  Interpretable, fast, and the right sanity-check floor -- if the ensemble
  can't beat this by a meaningful margin, the extra complexity isn't earning
  its keep.
- **Ensemble**: XGBoost with `scale_pos_weight` set to the train-set
  legit:fraud ratio, the boosted-tree equivalent of `class_weight="balanced"`.

Both use cost-sensitivity instead of resampling (SMOTE, undersampling,
etc.) because resampling synthesizes or discards real transactions, which
distorts the feature distributions (e.g. SMOTE-interpolated points between
two real frauds are not real transactions) and complicates the temporal
split. Reweighting the loss function achieves the same "pay more attention
to fraud" effect without touching the data itself.
"""

from __future__ import annotations

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from backend.app.ml.features import build_preprocessor


def build_baseline_pipeline(random_state: int = 42) -> Pipeline:
    """Cost-sensitive logistic regression baseline."""
    return Pipeline(
        steps=[
            ("preprocess", build_preprocessor()),
            (
                "classifier",
                LogisticRegression(
                    class_weight="balanced",
                    max_iter=1000,
                    random_state=random_state,
                ),
            ),
        ]
    )


def build_ensemble_pipeline(scale_pos_weight: float, random_state: int = 42) -> Pipeline:
    """XGBoost ensemble, cost-sensitive via `scale_pos_weight`."""
    return Pipeline(
        steps=[
            ("preprocess", build_preprocessor()),
            (
                "classifier",
                XGBClassifier(
                    n_estimators=300,
                    max_depth=4,
                    learning_rate=0.05,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    scale_pos_weight=scale_pos_weight,
                    eval_metric="aucpr",
                    random_state=random_state,
                    n_jobs=-1,
                ),
            ),
        ]
    )


def compute_scale_pos_weight(y: pd.Series) -> float:
    """n_legit / n_fraud on the given labels -- how much more each fraud example
    should weigh than a legit one to balance the loss function's gradient."""
    n_pos = int(y.sum())
    n_neg = len(y) - n_pos
    if n_pos == 0:
        raise ValueError("Cannot compute scale_pos_weight with zero positive (fraud) examples")
    return n_neg / n_pos

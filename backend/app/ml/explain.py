"""TreeSHAP explanation engine for the Phase 2 XGBoost champion model.

Why TreeSHAP (and not a model-agnostic explainer)
--------------------------------------------------
`shap.TreeExplainer` computes *exact* Shapley values for tree ensembles in
polynomial time by walking the trees directly, instead of approximating
them by sampling (as `KernelExplainer` would). For a fraud analyst tool,
"exact and fast enough to run per-alert in real time" matters more than
"works on any model" -- this module is XGBoost-specific by design.

Additivity and what "explaining fraud" actually means
-------------------------------------------------------
SHAP values satisfy `sum(shap_values) + base_value == raw_model_output`.
We explain the model's raw margin (log-odds) output rather than its
predicted probability, because TreeExplainer's exact/fast path only
supports margin space for XGBoost; converting to probability space would
require the slower "interventional" mode with a background dataset. This
doesn't change *which* features matter or their direction (log-odds and
probability move together monotonically via the sigmoid) -- it only means
the raw `shap_value` numbers are log-odds contributions, not probability
points. `explain_transaction` reports both the margin-space base value and
the actual predicted probability (from `predict_proba`) so the two are
never confused.

One-hot feature grouping
--------------------------
`merchant_category` is one-hot encoded into ~12 transformed columns. A raw
SHAP value per dummy column ("merchant_category_crypto_exchange" = +0.8,
all 11 sibling columns = 0) is not how a fraud analyst thinks about a
transaction. `explain_transaction` groups transformed columns back to
their original feature name and sums the group's SHAP values, which is
the standard approach for interpreting SHAP on one-hot encoded categorical
features.
"""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import shap
from sklearn.pipeline import Pipeline


def _sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def _build_feature_group_map(transformed_feature_names: list[str]) -> dict[str, str]:
    """Map each transformed (post-ColumnTransformer) feature name back to its
    original column name, collapsing one-hot dummy columns into one group.
    """
    mapping = {}
    for name in transformed_feature_names:
        if name.startswith("categorical__"):
            # All categorical__<category> dummy columns collapse to the base
            # feature (there is only one categorical input: merchant_category).
            mapping[name] = "merchant_category"
        elif "__" in name:
            mapping[name] = name.split("__", 1)[1]
        else:
            mapping[name] = name
    return mapping


class FraudExplainer:
    """Wraps a fitted (preprocess -> XGBClassifier) Pipeline with TreeSHAP."""

    def __init__(self, pipeline: Pipeline):
        self.pipeline = pipeline
        self.preprocessor = pipeline.named_steps["preprocess"]
        self.classifier = pipeline.named_steps["classifier"]
        self.explainer = shap.TreeExplainer(self.classifier)

        transformed_names = list(self.preprocessor.get_feature_names_out())
        self.transformed_feature_names = transformed_names
        self.feature_group_map = _build_feature_group_map(transformed_names)

    def _transform(self, X: pd.DataFrame) -> np.ndarray:
        transformed = self.preprocessor.transform(X)
        if hasattr(transformed, "toarray"):
            transformed = transformed.toarray()
        return np.asarray(transformed)

    def shap_values_for_batch(self, X: pd.DataFrame) -> np.ndarray:
        """Raw (n_rows, n_transformed_features) SHAP values in margin space."""
        transformed = self._transform(X)
        return self.explainer.shap_values(transformed)

    def global_feature_importance(self, X: pd.DataFrame, top_k: int = 15) -> list[dict]:
        """Mean absolute SHAP value per original feature across a batch of rows.

        This is the same "which features matter most overall" question a
        `shap.summary_plot` answers, aggregated to original (not one-hot)
        feature names and returned as JSON instead of a plot, since there is
        no frontend to render it yet (Phase 10).
        """
        shap_vals = self.shap_values_for_batch(X)
        mean_abs = np.abs(shap_vals).mean(axis=0)

        grouped: dict[str, float] = {}
        for name, val in zip(self.transformed_feature_names, mean_abs):
            base_name = self.feature_group_map[name]
            grouped[base_name] = grouped.get(base_name, 0.0) + float(val)

        ranked = sorted(grouped.items(), key=lambda kv: kv[1], reverse=True)
        return [{"feature": name, "mean_abs_shap": round(val, 6)} for name, val in ranked[:top_k]]

    def explain_transaction(self, row: pd.DataFrame, top_k: int = 8) -> dict:
        """Full explanation for one transaction (a 1-row DataFrame).

        Returns predicted probability, the margin-space base value (and its
        equivalent base probability), and the top_k original features
        ranked by |SHAP value|, each with the actual value seen and whether
        it pushed the prediction toward or away from fraud.
        """
        if len(row) != 1:
            raise ValueError(f"explain_transaction expects exactly 1 row, got {len(row)}")

        transformed = self._transform(row)
        shap_vals = self.explainer.shap_values(transformed)[0]
        base_value = float(np.asarray(self.explainer.expected_value).reshape(-1)[0])
        predicted_probability = float(self.pipeline.predict_proba(row)[0, 1])

        grouped: dict[str, float] = {}
        for name, val in zip(self.transformed_feature_names, shap_vals):
            base_name = self.feature_group_map[name]
            grouped[base_name] = grouped.get(base_name, 0.0) + float(val)

        contributors = []
        original_row = row.iloc[0]
        for feature, shap_value in sorted(grouped.items(), key=lambda kv: abs(kv[1]), reverse=True)[:top_k]:
            contributors.append(
                {
                    "feature": feature,
                    "value": _json_safe(original_row.get(feature)),
                    "shap_value": round(shap_value, 4),
                    "direction": "increases_fraud_risk" if shap_value > 0 else "decreases_fraud_risk",
                }
            )

        return {
            "predicted_probability": round(predicted_probability, 4),
            "base_value_margin": round(base_value, 4),
            "base_probability": round(_sigmoid(base_value), 4),
            "sum_shap_margin": round(float(sum(grouped.values())), 4),
            "top_contributors": contributors,
        }


def _json_safe(value):
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value

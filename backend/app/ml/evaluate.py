"""Evaluation metrics for imbalanced fraud classification.

Accuracy is intentionally absent from this module: at a 0.17% fraud rate,
predicting "legit" for every transaction scores ~99.8% accuracy while
catching zero fraud (see `preprocessing.analyze_class_imbalance`). Every
metric here is chosen to stay informative under extreme imbalance:

- PR-AUC (`average_precision_score`) summarizes precision/recall tradeoff
  across all thresholds without ROC-AUC's optimism (ROC's false-positive
  rate is diluted by the huge legitimate-transaction denominator).
- `recall_at_precision` answers the analyst-facing question: "if alerts
  must be at least X% likely to be real fraud, how much fraud do we catch?"
- `optimize_threshold_by_cost` turns the classifier's score into an actual
  operating decision by minimizing expected dollar cost, not an abstract
  metric.
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score, confusion_matrix, precision_recall_curve, roc_auc_score


def pr_auc_score(y_true, y_scores) -> float:
    return float(average_precision_score(y_true, y_scores))


def roc_auc(y_true, y_scores) -> float:
    return float(roc_auc_score(y_true, y_scores))


def recall_at_precision(y_true, y_scores, precision_target: float) -> dict:
    """Max recall achievable while keeping precision >= precision_target.

    Returns nulls if no threshold reaches the target precision.
    """
    precisions, recalls, thresholds = precision_recall_curve(y_true, y_scores)
    # precision_recall_curve returns len(thresholds) == len(precisions) - 1;
    # drop the last (threshold-less) precision/recall point to align them.
    precisions, recalls = precisions[:-1], recalls[:-1]

    eligible = np.where(precisions >= precision_target)[0]
    if eligible.size == 0:
        return {
            "precision_target": precision_target,
            "achieved_precision": None,
            "recall": None,
            "threshold": None,
        }

    best_idx = eligible[np.argmax(recalls[eligible])]
    return {
        "precision_target": precision_target,
        "achieved_precision": round(float(precisions[best_idx]), 4),
        "recall": round(float(recalls[best_idx]), 4),
        "threshold": round(float(thresholds[best_idx]), 4),
    }


def confusion_at_threshold(y_true, y_scores, threshold: float) -> dict:
    preds = (np.asarray(y_scores) >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, preds, labels=[0, 1]).ravel()
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {
        "threshold": round(float(threshold), 4),
        "tp": int(tp),
        "fp": int(fp),
        "tn": int(tn),
        "fn": int(fn),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def _expected_cost(y_true: np.ndarray, preds: np.ndarray, amounts: np.ndarray, cost_per_false_positive: float) -> float:
    fn_mask = (y_true == 1) & (preds == 0)
    fp_mask = (y_true == 0) & (preds == 1)
    return float(amounts[fn_mask].sum() + cost_per_false_positive * fp_mask.sum())


def optimize_threshold_by_cost(
    y_true,
    y_scores,
    amounts,
    cost_per_false_positive: float = 5.0,
    n_thresholds: int = 200,
) -> dict:
    """Pick the decision threshold minimizing expected dollar cost.

    Cost model: a missed fraud transaction (false negative) costs the
    issuer the full transaction amount; a false-positive alert costs a
    fixed investigation/customer-friction fee. This is how a real fraud
    team sets an operating threshold -- by minimizing $ lost to fraud plus
    $ spent on unnecessary reviews, not by eyeballing a PR curve.
    """
    y_true = np.asarray(y_true)
    y_scores = np.asarray(y_scores)
    amounts = np.asarray(amounts)

    thresholds = np.linspace(0.0, 1.0, n_thresholds)
    costs = [
        _expected_cost(y_true, (y_scores >= t).astype(int), amounts, cost_per_false_positive)
        for t in thresholds
    ]
    best_i = int(np.argmin(costs))

    default_cost = _expected_cost(y_true, (y_scores >= 0.5).astype(int), amounts, cost_per_false_positive)

    return {
        "best_threshold": round(float(thresholds[best_i]), 4),
        "best_cost": round(costs[best_i], 2),
        "cost_at_default_threshold_0.5": round(default_cost, 2),
        "savings_vs_default": round(default_cost - costs[best_i], 2),
        "cost_per_false_positive": cost_per_false_positive,
    }

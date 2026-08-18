import numpy as np
import pytest

from backend.app.ml.evaluate import (
    confusion_at_threshold,
    optimize_threshold_by_cost,
    pr_auc_score,
    recall_at_precision,
    roc_auc,
)


def test_pr_auc_perfect_separation_scores_one():
    y_true = [0, 0, 0, 1, 1]
    y_scores = [0.1, 0.2, 0.3, 0.9, 0.95]
    assert pr_auc_score(y_true, y_scores) == pytest.approx(1.0)


def test_roc_auc_perfect_separation_scores_one():
    y_true = [0, 0, 0, 1, 1]
    y_scores = [0.1, 0.2, 0.3, 0.9, 0.95]
    assert roc_auc(y_true, y_scores) == pytest.approx(1.0)


def test_pr_auc_random_scores_near_base_rate():
    rng = np.random.default_rng(0)
    y_true = (rng.random(2000) < 0.1).astype(int)
    y_scores = rng.random(2000)  # uncorrelated with y_true
    base_rate = y_true.mean()
    assert pr_auc_score(y_true, y_scores) == pytest.approx(base_rate, abs=0.05)


def test_confusion_at_threshold_counts():
    y_true = [0, 0, 1, 1, 1]
    y_scores = [0.1, 0.6, 0.2, 0.7, 0.8]
    # threshold 0.5 -> predictions: [0, 1, 0, 1, 1]
    result = confusion_at_threshold(y_true, y_scores, 0.5)
    assert result["tp"] == 2  # indices 3, 4
    assert result["fp"] == 1  # index 1
    assert result["fn"] == 1  # index 2
    assert result["tn"] == 1  # index 0
    assert result["precision"] == pytest.approx(2 / 3, abs=1e-3)
    assert result["recall"] == pytest.approx(2 / 3, abs=1e-3)


def test_confusion_at_threshold_zero_predicted_positive_has_zero_precision():
    y_true = [0, 1, 1]
    y_scores = [0.1, 0.2, 0.3]
    result = confusion_at_threshold(y_true, y_scores, 0.9)
    assert result["tp"] == 0
    assert result["fp"] == 0
    assert result["precision"] == 0.0


def test_recall_at_precision_finds_achievable_target():
    y_true = [0, 0, 0, 1, 1, 1]
    y_scores = [0.1, 0.2, 0.3, 0.7, 0.8, 0.9]
    result = recall_at_precision(y_true, y_scores, precision_target=0.9)
    assert result["recall"] is not None
    assert result["achieved_precision"] >= 0.9


def test_recall_at_precision_returns_none_when_unachievable():
    y_true = [0, 1, 0, 1, 0, 1]
    y_scores = [0.9, 0.1, 0.9, 0.1, 0.9, 0.1]  # perfectly anti-correlated
    result = recall_at_precision(y_true, y_scores, precision_target=0.99)
    assert result["recall"] is None
    assert result["threshold"] is None


def test_optimize_threshold_zero_fp_cost_favors_catching_everything():
    y_true = np.array([0] * 100 + [1] * 5)
    y_scores = np.array(list(np.linspace(0.0, 0.4, 100)) + list(np.linspace(0.6, 1.0, 5)))
    amounts = np.array([50.0] * 100 + [500.0] * 5)

    result = optimize_threshold_by_cost(y_true, y_scores, amounts, cost_per_false_positive=0.0001)
    # With near-zero FP cost, the optimal threshold should be low enough to catch all fraud.
    assert result["best_threshold"] <= 0.6


def test_optimize_threshold_high_fp_cost_favors_precision():
    y_true = np.array([0] * 100 + [1] * 2)
    y_scores = np.array(list(np.linspace(0.0, 0.6, 100)) + [0.95, 0.98])
    amounts = np.array([10.0] * 100 + [15.0] * 2)  # fraud amounts are tiny

    # Huge FP cost relative to fraud amounts -> optimal threshold should be high
    # (avoid flagging anything unless it's very likely fraud).
    result = optimize_threshold_by_cost(y_true, y_scores, amounts, cost_per_false_positive=1000.0)
    assert result["best_threshold"] >= 0.6


def test_optimize_threshold_reports_savings_vs_default():
    y_true = np.array([0] * 50 + [1] * 5)
    y_scores = np.array(list(np.linspace(0.0, 0.3, 50)) + list(np.linspace(0.7, 1.0, 5)))
    amounts = np.array([20.0] * 50 + [300.0] * 5)
    result = optimize_threshold_by_cost(y_true, y_scores, amounts, cost_per_false_positive=5.0)
    assert result["best_cost"] <= result["cost_at_default_threshold_0.5"]
    assert result["savings_vs_default"] >= 0

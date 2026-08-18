"""CLI: train the Phase 2 baseline + ensemble fraud models, cross-validate,
evaluate on PR-AUC/recall-at-precision/confusion matrix, optimize the
decision threshold by expected dollar cost, and save artifacts + a report.

Usage
-----
    python scripts/train_model.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json

import joblib
from sklearn.model_selection import StratifiedKFold, cross_val_score

from backend.app.core.config import get_settings
from backend.app.core.logging_config import configure_logging, get_logger
from backend.app.ml.evaluate import (
    confusion_at_threshold,
    optimize_threshold_by_cost,
    pr_auc_score,
    recall_at_precision,
    roc_auc,
)
from backend.app.ml.features import prepare_feature_frame
from backend.app.ml.models import build_baseline_pipeline, build_ensemble_pipeline, compute_scale_pos_weight
from backend.app.ml.preprocessing import TARGET_COLUMN, load_split

logger = get_logger(__name__)

PRECISION_TARGETS = [0.5, 0.75, 0.9]


def cross_validate(name, pipeline, X, y, cv_folds, seed) -> dict:
    cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=seed)
    scores = cross_val_score(pipeline, X, y, cv=cv, scoring="average_precision", n_jobs=-1)
    logger.info("%s CV PR-AUC: mean=%.4f std=%.4f folds=%s", name, scores.mean(), scores.std(), [round(s, 4) for s in scores])
    return {"mean": round(float(scores.mean()), 4), "std": round(float(scores.std()), 4), "folds": [round(float(s), 4) for s in scores]}


def evaluate_on_split(name: str, y_true, y_scores) -> dict:
    result = {
        "pr_auc": round(pr_auc_score(y_true, y_scores), 4),
        "roc_auc": round(roc_auc(y_true, y_scores), 4),
        "confusion_at_0.5": confusion_at_threshold(y_true, y_scores, 0.5),
        "recall_at_precision": [recall_at_precision(y_true, y_scores, p) for p in PRECISION_TARGETS],
    }
    logger.info(
        "%s: PR-AUC=%.4f ROC-AUC=%.4f  recall@P>=0.9=%s",
        name,
        result["pr_auc"],
        result["roc_auc"],
        result["recall_at_precision"][-1]["recall"],
    )
    return result


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)
    settings.ensure_data_dirs()

    logger.info("Loading train/val/test splits")
    train_df = load_split(settings.train_path)
    val_df = load_split(settings.val_path)
    test_df = load_split(settings.test_path)

    X_train = prepare_feature_frame(train_df)
    y_train = train_df[TARGET_COLUMN]
    X_val = prepare_feature_frame(val_df)
    y_val = val_df[TARGET_COLUMN]
    X_test = prepare_feature_frame(test_df)
    y_test = test_df[TARGET_COLUMN]

    scale_pos_weight = compute_scale_pos_weight(y_train)
    logger.info("Train fraud rate=%.4f%%, scale_pos_weight=%.2f", y_train.mean() * 100, scale_pos_weight)

    baseline = build_baseline_pipeline(random_state=settings.random_seed)
    ensemble = build_ensemble_pipeline(scale_pos_weight=scale_pos_weight, random_state=settings.random_seed)

    logger.info("Running %d-fold cross-validation on train split", settings.cv_folds)
    cv_results = {
        "baseline_logistic_regression": cross_validate("baseline", baseline, X_train, y_train, settings.cv_folds, settings.random_seed),
        "xgboost_ensemble": cross_validate("ensemble", ensemble, X_train, y_train, settings.cv_folds, settings.random_seed),
    }

    logger.info("Fitting baseline on full train split")
    baseline.fit(X_train, y_train)
    logger.info("Fitting ensemble on full train split")
    ensemble.fit(X_train, y_train)

    val_scores = {
        "baseline_logistic_regression": baseline.predict_proba(X_val)[:, 1],
        "xgboost_ensemble": ensemble.predict_proba(X_val)[:, 1],
    }
    val_results = {name: evaluate_on_split(name, y_val, scores) for name, scores in val_scores.items()}

    champion_name = max(val_results, key=lambda n: val_results[n]["pr_auc"])
    champion_model = baseline if champion_name == "baseline_logistic_regression" else ensemble
    champion_val_scores = val_scores[champion_name]
    logger.info("Champion model (by val PR-AUC): %s", champion_name)

    threshold_result = optimize_threshold_by_cost(
        y_val,
        champion_val_scores,
        val_df["amount"].values,
        cost_per_false_positive=settings.cost_per_false_positive,
    )
    best_threshold = threshold_result["best_threshold"]
    logger.info(
        "Cost-optimized threshold=%.4f (cost $%.2f vs $%.2f at default 0.5, saving $%.2f)",
        best_threshold,
        threshold_result["best_cost"],
        threshold_result["cost_at_default_threshold_0.5"],
        threshold_result["savings_vs_default"],
    )

    champion_test_scores = champion_model.predict_proba(X_test)[:, 1]
    test_results = evaluate_on_split(f"{champion_name} (test, held-out)", y_test, champion_test_scores)
    test_results["confusion_at_optimized_threshold"] = confusion_at_threshold(y_test, champion_test_scores, best_threshold)
    logger.info(
        "Champion on TEST @ optimized threshold: %s",
        test_results["confusion_at_optimized_threshold"],
    )

    joblib.dump(baseline, settings.baseline_model_path)
    joblib.dump(ensemble, settings.ensemble_model_path)
    logger.info("Saved models -> %s, %s", settings.baseline_model_path, settings.ensemble_model_path)

    report = {
        "scale_pos_weight": round(scale_pos_weight, 4),
        "cross_validation": cv_results,
        "validation_results": val_results,
        "champion_model": champion_name,
        "threshold_optimization": threshold_result,
        "test_results_champion_held_out": test_results,
    }
    with open(settings.model_evaluation_report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    logger.info("Wrote model evaluation report -> %s", settings.model_evaluation_report_path)


if __name__ == "__main__":
    main()

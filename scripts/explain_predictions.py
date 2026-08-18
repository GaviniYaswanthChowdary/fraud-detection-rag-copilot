"""CLI: TreeSHAP explanations for the Phase 2 champion model.

Loads the champion model chosen in scripts/train_model.py, computes global
feature importance over a sample of the test set, and prints/saves
per-transaction explanations for a handful of illustrative cases: the
model's most confident correct fraud catches, its worst false positive
(flagged a legit transaction with high confidence), and its worst false
negative (missed a real fraud with high confidence) -- the three cases an
analyst actually needs to see to trust or challenge the model.

Usage
-----
    python scripts/explain_predictions.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import joblib

from backend.app.core.config import get_settings
from backend.app.core.logging_config import configure_logging, get_logger
from backend.app.ml.explain import FraudExplainer
from backend.app.ml.features import prepare_feature_frame
from backend.app.ml.preprocessing import TARGET_COLUMN, load_split

logger = get_logger(__name__)

GLOBAL_IMPORTANCE_SAMPLE_SIZE = 5000


def load_champion_model(settings):
    with open(settings.model_evaluation_report_path, "r", encoding="utf-8") as f:
        report = json.load(f)
    champion_name = report["champion_model"]
    threshold = report["threshold_optimization"]["best_threshold"]
    model_path = settings.baseline_model_path if champion_name == "baseline_logistic_regression" else settings.ensemble_model_path
    if champion_name != "xgboost_ensemble":
        raise ValueError(
            f"TreeSHAP explanation requires the XGBoost model; champion is '{champion_name}'. "
            "Re-run scripts/train_model.py or adjust cost settings so XGBoost wins, "
            "or extend FraudExplainer for linear models (SHAP LinearExplainer)."
        )
    model = joblib.load(model_path)
    logger.info("Loaded champion model '%s' (threshold=%.4f) from %s", champion_name, threshold, model_path)
    return model, champion_name, threshold


def describe_transaction(test_df, idx: int, label: str) -> dict:
    row = test_df.loc[[idx]]
    return {
        "label": label,
        "transaction_id": row["transaction_id"].iloc[0],
        "actual_is_fraud": int(row[TARGET_COLUMN].iloc[0]),
        "fraud_type": str(row["fraud_type"].iloc[0]),
    }


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)

    model, champion_name, threshold = load_champion_model(settings)
    test_df = load_split(settings.test_path)
    X_test = prepare_feature_frame(test_df)

    explainer = FraudExplainer(model)

    sample_n = min(GLOBAL_IMPORTANCE_SAMPLE_SIZE, len(X_test))
    sample_idx = X_test.sample(n=sample_n, random_state=settings.random_seed).index
    logger.info("Computing global feature importance on %d sampled test rows", sample_n)
    global_importance = explainer.global_feature_importance(X_test.loc[sample_idx])

    print("\nGlobal feature importance (mean |SHAP| in log-odds, test sample)")
    print("-" * 68)
    for entry in global_importance:
        print(f"  {entry['feature']:<28s} {entry['mean_abs_shap']:.4f}")

    scores = model.predict_proba(X_test)[:, 1]
    test_df = test_df.reset_index(drop=True)
    test_df["_pred_proba"] = scores
    test_df["_pred_fraud"] = (scores >= threshold).astype(int)

    examples = []

    true_positives = test_df[(test_df[TARGET_COLUMN] == 1) & (test_df["_pred_fraud"] == 1)]
    for idx in true_positives.sort_values("_pred_proba", ascending=False).head(3).index:
        examples.append(describe_transaction(test_df, idx, "true_positive_high_confidence"))

    false_positives = test_df[(test_df[TARGET_COLUMN] == 0) & (test_df["_pred_fraud"] == 1)]
    if not false_positives.empty:
        idx = false_positives.sort_values("_pred_proba", ascending=False).index[0]
        examples.append(describe_transaction(test_df, idx, "false_positive_worst"))

    false_negatives = test_df[(test_df[TARGET_COLUMN] == 1) & (test_df["_pred_fraud"] == 0)]
    if not false_negatives.empty:
        idx = false_negatives.sort_values("_pred_proba", ascending=True).index[0]
        examples.append(describe_transaction(test_df, idx, "false_negative_worst"))

    explained_examples = []
    print("\nPer-transaction explanations")
    print("=" * 68)
    for example in examples:
        idx = test_df.index[test_df["transaction_id"] == example["transaction_id"]][0]
        row = X_test.loc[[idx]]
        explanation = explainer.explain_transaction(row)

        print(f"\n[{example['label']}] {example['transaction_id']}  actual_fraud={example['actual_is_fraud']} ({example['fraud_type']})")
        print(f"  predicted_probability = {explanation['predicted_probability']}")
        print(f"  base_probability (average txn)  = {explanation['base_probability']}")
        for c in explanation["top_contributors"]:
            arrow = "^" if c["shap_value"] > 0 else "v"
            print(f"    {arrow} {c['feature']:<26s} value={c['value']!r:<20} shap={c['shap_value']:+.4f} ({c['direction']})")

        explained_examples.append({**example, "explanation": explanation})

    output_path = settings.processed_data_dir / "shap_explanations.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "champion_model": champion_name,
                "threshold": threshold,
                "global_feature_importance": global_importance,
                "example_explanations": explained_examples,
            },
            f,
            indent=2,
            default=str,
        )
    logger.info("Wrote SHAP explanation report -> %s", output_path)


if __name__ == "__main__":
    main()

import math

import pytest

from backend.app.ml.data_generator import generate_dataset
from backend.app.ml.explain import FraudExplainer
from backend.app.ml.features import prepare_feature_frame
from backend.app.ml.models import build_ensemble_pipeline, compute_scale_pos_weight
from backend.app.ml.preprocessing import TARGET_COLUMN, time_based_split


@pytest.fixture(scope="module")
def fitted_explainer_and_data():
    df = generate_dataset(n_transactions=12_000, fraud_rate=0.02, seed=33)
    train_df, val_df, _ = time_based_split(df, train_frac=0.7, val_frac=0.15)
    X_train = prepare_feature_frame(train_df)
    y_train = train_df[TARGET_COLUMN]

    pipeline = build_ensemble_pipeline(scale_pos_weight=compute_scale_pos_weight(y_train), random_state=3)
    pipeline.fit(X_train, y_train)

    X_val = prepare_feature_frame(val_df)
    explainer = FraudExplainer(pipeline)
    return explainer, X_val


def test_explain_transaction_returns_expected_shape(fitted_explainer_and_data):
    explainer, X_val = fitted_explainer_and_data
    row = X_val.iloc[[0]]
    result = explainer.explain_transaction(row, top_k=5)

    assert 0.0 <= result["predicted_probability"] <= 1.0
    assert 0.0 <= result["base_probability"] <= 1.0
    assert len(result["top_contributors"]) <= 5
    for c in result["top_contributors"]:
        assert c["direction"] in {"increases_fraud_risk", "decreases_fraud_risk"}


def test_explain_transaction_satisfies_shap_additivity(fitted_explainer_and_data):
    explainer, X_val = fitted_explainer_and_data
    row = X_val.iloc[[10]]
    result = explainer.explain_transaction(row, top_k=100)  # top_k large enough to capture all features

    margin = result["base_value_margin"] + result["sum_shap_margin"]
    reconstructed_probability = 1.0 / (1.0 + math.exp(-margin))
    assert reconstructed_probability == pytest.approx(result["predicted_probability"], abs=1e-3)


def test_explain_transaction_rejects_multi_row_input(fitted_explainer_and_data):
    explainer, X_val = fitted_explainer_and_data
    with pytest.raises(ValueError):
        explainer.explain_transaction(X_val.iloc[:2])


def test_one_hot_columns_are_grouped_back_to_merchant_category(fitted_explainer_and_data):
    explainer, X_val = fitted_explainer_and_data
    row = X_val.iloc[[0]]
    result = explainer.explain_transaction(row, top_k=100)

    feature_names = [c["feature"] for c in result["top_contributors"]]
    merchant_category_entries = [f for f in feature_names if f.startswith("merchant_category")]
    assert merchant_category_entries == ["merchant_category"]


def test_global_feature_importance_structure(fitted_explainer_and_data):
    explainer, X_val = fitted_explainer_and_data
    importance = explainer.global_feature_importance(X_val.iloc[:200], top_k=5)

    assert len(importance) <= 5
    assert all("feature" in entry and "mean_abs_shap" in entry for entry in importance)
    # sorted descending by importance
    values = [entry["mean_abs_shap"] for entry in importance]
    assert values == sorted(values, reverse=True)


def test_global_feature_importance_ranks_amount_and_distance_highly(fitted_explainer_and_data):
    """The generator makes amount/distance features strongly separate fraud from
    legit (see Phase 1 EDA report), so they should dominate global importance."""
    explainer, X_val = fitted_explainer_and_data
    importance = explainer.global_feature_importance(X_val, top_k=15)
    top_features = {entry["feature"] for entry in importance[:6]}

    assert top_features & {"amount", "distance_from_home_km", "distance_from_last_txn_km", "ratio_to_avg_amount"}

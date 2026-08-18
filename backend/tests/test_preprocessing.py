import pandas as pd
import pytest

from backend.app.ml.data_generator import generate_dataset
from backend.app.ml.preprocessing import (
    TARGET_COLUMN,
    analyze_class_imbalance,
    analyze_fraud_types,
    build_eda_report,
    get_model_feature_columns,
    time_based_split,
)


@pytest.fixture
def df():
    return generate_dataset(n_transactions=20_000, fraud_rate=0.01, seed=99)


def test_time_based_split_sizes(df):
    train, val, test = time_based_split(df, train_frac=0.70, val_frac=0.15)
    assert len(train) + len(val) + len(test) == len(df)
    assert abs(len(train) / len(df) - 0.70) < 0.01
    assert abs(len(val) / len(df) - 0.15) < 0.01


def test_time_based_split_has_no_leakage(df):
    train, val, test = time_based_split(df, train_frac=0.70, val_frac=0.15)
    assert train["timestamp"].max() <= val["timestamp"].min()
    assert val["timestamp"].max() <= test["timestamp"].min()


def test_time_based_split_rejects_invalid_fractions(df):
    with pytest.raises(ValueError):
        time_based_split(df, train_frac=0.8, val_frac=0.3)


def test_analyze_class_imbalance_on_known_data():
    small = pd.DataFrame({TARGET_COLUMN: [0] * 990 + [1] * 10})
    stats = analyze_class_imbalance(small)
    assert stats["n_transactions"] == 1000
    assert stats["n_fraud"] == 10
    assert stats["n_legit"] == 990
    assert stats["fraud_rate"] == pytest.approx(0.01)
    assert stats["imbalance_ratio_legit_to_fraud"] == pytest.approx(99.0)
    assert stats["majority_class_accuracy"] == pytest.approx(0.99)


def test_analyze_fraud_types_breakdown(df):
    breakdown = analyze_fraud_types(df)
    assert sum(breakdown.values()) == int(df[TARGET_COLUMN].sum())
    assert set(breakdown.keys()).issubset(
        {"card_not_present", "account_takeover", "velocity_burst", "travel_anomaly"}
    )


def test_get_model_feature_columns_excludes_leakage_and_ids(df):
    features = get_model_feature_columns(df)
    assert "fraud_type" not in features
    assert "transaction_id" not in features
    assert "timestamp" not in features
    assert "is_fraud" not in features
    assert "amount" in features
    assert "merchant_category" in features


def test_build_eda_report_structure(df):
    train, val, test = time_based_split(df)
    report = build_eda_report(train, val, test)
    assert report["split_sizes"]["total"] == len(df)
    assert "overall_imbalance" in report
    assert "fraud_type_breakdown" in report
    assert "numeric_feature_summary" in report
    assert "amount" in report["numeric_feature_summary"]
    # Fraud transactions should show a materially higher amount ratio-to-average
    # than legit ones -- this is the signal Phase 2's model will learn from.
    ratio_stats = report["numeric_feature_summary"]["ratio_to_avg_amount"]
    assert ratio_stats["fraud_mean"] > ratio_stats["legit_mean"]

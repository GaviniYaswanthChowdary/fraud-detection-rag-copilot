import pandas.testing as pdt
import pytest

from backend.app.ml.data_generator import (
    FRAUD_TYPES,
    GenerationConfig,
    generate_dataset,
)


@pytest.fixture
def small_df():
    return generate_dataset(n_transactions=20_000, fraud_rate=0.01, seed=7)


def test_row_count_matches_request(small_df):
    assert len(small_df) == 20_000


def test_fraud_rate_within_tolerance(small_df):
    actual_rate = small_df["is_fraud"].mean()
    assert actual_rate == pytest.approx(0.01, abs=0.002)


def test_expected_columns_present(small_df):
    expected = {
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
    }
    assert expected.issubset(set(small_df.columns))


def test_no_nulls(small_df):
    assert small_df.isnull().sum().sum() == 0


def test_transaction_ids_unique(small_df):
    assert small_df["transaction_id"].is_unique


def test_amounts_are_positive(small_df):
    assert (small_df["amount"] > 0).all()


def test_legit_rows_have_no_fraud_type(small_df):
    legit = small_df[small_df["is_fraud"] == 0]
    assert (legit["fraud_type"] == "none").all()


def test_fraud_rows_have_valid_fraud_type(small_df):
    fraud = small_df[small_df["is_fraud"] == 1]
    assert set(fraud["fraud_type"].unique()).issubset(set(FRAUD_TYPES))
    assert (fraud["fraud_type"] != "none").all()


def test_deterministic_with_same_seed():
    df1 = generate_dataset(n_transactions=5_000, fraud_rate=0.01, seed=123)
    df2 = generate_dataset(n_transactions=5_000, fraud_rate=0.01, seed=123)
    pdt.assert_frame_equal(df1, df2)


def test_different_seeds_produce_different_data():
    df1 = generate_dataset(n_transactions=5_000, fraud_rate=0.01, seed=1)
    df2 = generate_dataset(n_transactions=5_000, fraud_rate=0.01, seed=2)
    assert not df1["amount"].equals(df2["amount"])


def test_fraud_type_weights_must_sum_to_one():
    with pytest.raises(ValueError):
        GenerationConfig(fraud_type_weights={"card_not_present": 0.5, "account_takeover": 0.2})


def test_invalid_fraud_rate_rejected():
    with pytest.raises(ValueError):
        GenerationConfig(fraud_rate=1.5)


def test_travel_anomaly_rows_are_far_from_home(small_df):
    travel = small_df[small_df["fraud_type"] == "travel_anomaly"]
    assert travel["distance_from_home_km"].median() > 400


def test_velocity_burst_rows_have_high_transaction_counts(small_df):
    velocity = small_df[small_df["fraud_type"] == "velocity_burst"]
    legit = small_df[small_df["is_fraud"] == 0]
    assert velocity["num_txn_last_1h"].mean() > legit["num_txn_last_1h"].mean()

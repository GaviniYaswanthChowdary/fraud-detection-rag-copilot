import pytest

from backend.app.ml.data_generator import generate_dataset
from backend.app.ml.features import (
    BOOLEAN_COLUMNS,
    CATEGORICAL_COLUMNS,
    NUMERIC_COLUMNS,
    build_preprocessor,
    prepare_feature_frame,
)


@pytest.fixture
def df():
    return generate_dataset(n_transactions=2_000, fraud_rate=0.02, seed=11)


def test_prepare_feature_frame_selects_expected_columns(df):
    features = prepare_feature_frame(df)
    assert set(features.columns) == set(CATEGORICAL_COLUMNS + NUMERIC_COLUMNS + BOOLEAN_COLUMNS)
    assert len(features) == len(df)


def test_prepare_feature_frame_casts_booleans_to_int(df):
    features = prepare_feature_frame(df)
    for col in BOOLEAN_COLUMNS:
        assert features[col].dtype.kind in "iu"
        assert set(features[col].unique()).issubset({0, 1})


def test_prepare_feature_frame_raises_on_missing_column(df):
    broken = df.drop(columns=["amount"])
    with pytest.raises(ValueError, match="amount"):
        prepare_feature_frame(broken)


def test_preprocessor_fit_transform_shape(df):
    features = prepare_feature_frame(df)
    preprocessor = build_preprocessor()
    transformed = preprocessor.fit_transform(features)

    n_categories = df["merchant_category"].nunique()
    expected_cols = n_categories + len(NUMERIC_COLUMNS) + len(BOOLEAN_COLUMNS)
    assert transformed.shape == (len(df), expected_cols)


def test_preprocessor_handles_unseen_category_at_transform_time(df):
    features = prepare_feature_frame(df)
    preprocessor = build_preprocessor()
    preprocessor.fit(features.iloc[:1000])

    unseen = features.iloc[1000:1010].copy()
    unseen["merchant_category"] = "totally_new_category"
    transformed = preprocessor.transform(unseen)
    assert transformed.shape[0] == 10

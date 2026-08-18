import pytest

from backend.app.ml.data_generator import generate_dataset
from backend.app.ml.evaluate import pr_auc_score
from backend.app.ml.features import prepare_feature_frame
from backend.app.ml.models import build_baseline_pipeline, build_ensemble_pipeline, compute_scale_pos_weight
from backend.app.ml.preprocessing import TARGET_COLUMN, time_based_split


@pytest.fixture(scope="module")
def split_data():
    df = generate_dataset(n_transactions=15_000, fraud_rate=0.02, seed=55)
    train_df, val_df, _ = time_based_split(df, train_frac=0.7, val_frac=0.15)
    X_train = prepare_feature_frame(train_df)
    y_train = train_df[TARGET_COLUMN]
    X_val = prepare_feature_frame(val_df)
    y_val = val_df[TARGET_COLUMN]
    return X_train, y_train, X_val, y_val


def test_compute_scale_pos_weight():
    import pandas as pd

    y = pd.Series([0] * 990 + [1] * 10)
    assert compute_scale_pos_weight(y) == pytest.approx(99.0)


def test_compute_scale_pos_weight_rejects_no_positives():
    import pandas as pd

    y = pd.Series([0] * 10)
    with pytest.raises(ValueError):
        compute_scale_pos_weight(y)


def test_baseline_pipeline_beats_random_guessing(split_data):
    X_train, y_train, X_val, y_val = split_data
    pipeline = build_baseline_pipeline(random_state=1)
    pipeline.fit(X_train, y_train)
    scores = pipeline.predict_proba(X_val)[:, 1]

    base_rate = y_val.mean()
    assert pr_auc_score(y_val, scores) > base_rate


def test_ensemble_pipeline_beats_random_guessing(split_data):
    X_train, y_train, X_val, y_val = split_data
    scale_pos_weight = compute_scale_pos_weight(y_train)
    pipeline = build_ensemble_pipeline(scale_pos_weight=scale_pos_weight, random_state=1)
    pipeline.fit(X_train, y_train)
    scores = pipeline.predict_proba(X_val)[:, 1]

    base_rate = y_val.mean()
    assert pr_auc_score(y_val, scores) > base_rate


def test_predict_proba_returns_valid_probabilities(split_data):
    X_train, y_train, X_val, _ = split_data
    pipeline = build_baseline_pipeline(random_state=1)
    pipeline.fit(X_train, y_train)
    scores = pipeline.predict_proba(X_val)[:, 1]

    assert (scores >= 0).all() and (scores <= 1).all()

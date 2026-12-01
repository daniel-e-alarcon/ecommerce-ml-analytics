import joblib
import numpy as np
import pandas as pd
import pytest

from sklearn.utils.validation import check_is_fitted
from sklearn.exceptions import NotFittedError

from preprocess_data import (
    FINAL_INPUT_FEATURES,
    add_freight_share,
    build_final_preprocessor
)
from train_logistic_regression import build_final_model
from model_evaluation import evaluate_model, calculate_metrics


# 1. Synthetic test data

@pytest.fixture
def sample_data():
    X = pd.DataFrame({
        "promised_days": [5, 10, 15, 20],
        "distinct_seller_states": [1, 1, 1, 1],
        "item_count": [1, 2, 1, 2],
        "distinct_products": [1, 2, 1, 2],
        "distinct_sellers": [1, 1, 1, 1],
        "total_item_price": [100.0, 200.0, 150.0, 80.0],
        "total_freight": [20.0, 30.0, 15.0, 10.0],
        "total_item_weight_g": [500.0, 800.0, np.nan, 300.0],
        "total_item_volume_cm3": [1000.0, 2000.0, 1500.0, 800.0],
        "distinct_categories": [1, 1, 1, 1],
        "purchase_month": [1, 2, 3, 4],
        "purchase_weekday": [0, 1, 2, 3],
        "purchase_hour": [10, 12, 14, 16],
        "customer_state": ["SP", "RJ", "SP", "MG"],
        "seller_state": ["SP", "SP", None, "MG"],
        "single_product_category": ["books", "books", None, "toys"],
        "all_sellers_same_state": [True, True, None, True],
        "has_boleto_payment": [False, True, False, True],
        "missing_seller_state_items": [0, 0, 1, 0],
        "missing_category_items": [0, 0, 1, 0]
    })

    y = np.array([0, 1, 0, 1])

    return X[FINAL_INPUT_FEATURES], y


# 2. Feature engineering

def test_freight_share():
    X = pd.DataFrame({
        "total_item_price": [80.0, 0.0, -20.0, np.nan],
        "total_freight": [20.0, 0.0, 10.0, 10.0]
    })

    original = X.copy(deep=True)
    result = add_freight_share(X)

    expected = np.array([0.2, np.nan, np.nan, np.nan])

    np.testing.assert_allclose(
        result["freight_share"],
        expected,
        equal_nan=True
    )

    pd.testing.assert_frame_equal(X, original)


# 3. Missing values and unseen categories

def test_preprocessing(sample_data):
    X, _ = sample_data

    preprocessor = build_final_preprocessor()
    transformed_train = preprocessor.fit_transform(X)

    X_new = X.copy()
    X_new.loc[0, "customer_state"] = "UNSEEN_STATE"
    X_new.loc[0, "total_item_weight_g"] = np.nan

    transformed_new = preprocessor.transform(X_new)

    assert transformed_train.shape == transformed_new.shape
    assert np.isfinite(transformed_train).all()
    assert np.isfinite(transformed_new).all()


# 4. Independent model instances

def test_pipeline_independence(sample_data):
    X, y = sample_data

    model_a = build_final_model()
    model_b = build_final_model()

    assert (
        model_a.named_steps["preprocessing"]
        is not model_b.named_steps["preprocessing"]
    )

    model_a.fit(X, y)

    with pytest.raises(NotFittedError):
        check_is_fitted(model_b.named_steps["classifier"])

    reference = model_a.predict_proba(X)

    model_b.fit(X, 1 - y)

    np.testing.assert_array_equal(
        reference,
        model_a.predict_proba(X)
    )


# 5. Evaluation metric correctness

def test_evaluation_metrics():
    y = np.array([1, 0, 1, 0])
    probabilities = np.array([0.9, 0.2, 0.8, 0.1])

    results = evaluate_model(
        "Synthetic model",
        y,
        probabilities,
        probabilities=probabilities
    )

    assert results["average_precision"] == pytest.approx(1.0)
    assert results["roc_auc"] == pytest.approx(1.0)
    assert results["brier_score"] == pytest.approx(0.025)
    assert results["precision_at_10"] == pytest.approx(1.0)
    assert results["recall_at_10"] == pytest.approx(0.5)
    assert results["lift_at_10"] == pytest.approx(2.0)

    bootstrap_metrics = calculate_metrics(y, probabilities)

    for metric, value in bootstrap_metrics.items():
        assert value == pytest.approx(results[metric])


# 6. Serialization equivalence

def test_serialization(sample_data, tmp_path):
    X, y = sample_data

    model = build_final_model()
    model.fit(X, y)

    reference = model.predict_proba(X)

    model_path = tmp_path / "test_model.joblib"

    joblib.dump(model, model_path)
    loaded_model = joblib.load(model_path)

    np.testing.assert_array_equal(
        reference,
        loaded_model.predict_proba(X)
    )
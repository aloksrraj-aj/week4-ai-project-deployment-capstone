"""
tests/test_app.py
Comprehensive pytest quality-assurance suite for the
Iris Flower Species Prediction System.

Run:
    pytest -v
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import create_app, validate_measurements

MODEL_PATH = ROOT_DIR / "model" / "iris_model.joblib"
METADATA_PATH = ROOT_DIR / "model" / "model_metadata.json"


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_model_file_exists_and_loads():
    assert MODEL_PATH.exists(), "Run train_model.py first to create model/iris_model.joblib"
    model = joblib.load(MODEL_PATH)
    assert hasattr(model, "predict")
    assert hasattr(model, "predict_proba")


def test_model_metadata_exists_and_valid():
    assert METADATA_PATH.exists(), "Run train_model.py first to create model/model_metadata.json"
    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    assert len(meta["feature_names"]) == 4
    assert len(meta["target_names"]) == 3
    assert "model_version" in meta
    assert "package_versions" in meta


def test_model_serialization_consistency():
    model_a = joblib.load(MODEL_PATH)
    model_b = joblib.load(MODEL_PATH)
    meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    sample = pd.DataFrame([[5.1, 3.5, 1.4, 0.2], [6.7, 3.1, 5.6, 2.4]], columns=meta["feature_names"])
    assert np.array_equal(model_a.predict(sample), model_b.predict(sample))
    assert np.allclose(model_a.predict_proba(sample), model_b.predict_proba(sample), atol=1e-12)


def test_validation_accepts_valid_measurements():
    cleaned, errors = validate_measurements(
        {"sepal_length": "5.1", "sepal_width": 3.5, "petal_length": "1.4", "petal_width": 0.2}
    )
    assert errors == []
    assert cleaned == {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}


@pytest.mark.parametrize(
    "payload",
    [
        {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4},  # missing key
        {"sepal_length": "abc", "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # string
        {"sepal_length": -1.2, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # negative
        {"sepal_length": 0.0, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # zero
        {"sepal_length": 50.0, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # unreasonable
        {"sepal_length": True, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # bool
        {"sepal_length": float("nan"), "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # NaN
        {"sepal_length": float("inf"), "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # Inf
        {"sepal_length": None, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # None
        {"sepal_length": 10**400, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},  # Overflow int
    ],
)
def test_validation_rejects_invalid_measurements(payload):
    cleaned, errors = validate_measurements(payload)
    assert cleaned is None
    assert len(errors) >= 1


def test_homepage_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Iris Flower Species Prediction System" in response.data


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert data["model_loaded"] is True


def test_api_info_endpoint(client):
    response = client.get("/api/info")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data["features"]) == 4
    assert len(data["supported_classes"]) == 3


def test_form_predict_valid(client):
    response = client.post(
        "/predict",
        data={"sepal_length": "5.1", "sepal_width": "3.5", "petal_length": "1.4", "petal_width": "0.2"},
    )
    assert response.status_code == 200
    assert b"Iris Setosa" in response.data


def test_form_predict_invalid_returns_400(client):
    response = client.post(
        "/predict",
        data={"sepal_length": "-5", "sepal_width": "3.5", "petal_length": "1.4", "petal_width": "0.2"},
    )
    assert response.status_code == 400


def test_api_predict_valid_probabilities_sum_to_one(client):
    response = client.post(
        "/api/predict",
        json={"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["predicted_species"] == "Iris Setosa"
    prob_sum = sum(data["probabilities"].values())
    assert abs(prob_sum - 1.0) < 0.01


def test_api_predict_rejects_bad_content_type(client):
    response = client.post("/api/predict", data="not json", content_type="text/plain")
    assert response.status_code == 415


def test_api_predict_rejects_malformed_json(client):
    response = client.post("/api/predict", data="{bad", content_type="application/json")
    assert response.status_code == 400


def test_unknown_api_route_returns_json_404(client):
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
    assert response.is_json
    assert b"Traceback" not in response.data


def test_api_predict_rejects_non_object_json_array(client):
    response = client.post("/api/predict", data="[5.1, 3.5, 1.4, 0.2]", content_type="application/json")
    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid Request Format"

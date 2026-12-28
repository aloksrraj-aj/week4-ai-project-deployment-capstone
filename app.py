"""
app.py
Production Flask Web Application and Prediction API for the
Iris Flower Species Prediction System (YuvaIntern Week 4 Capstone).

Endpoints:
    GET  /            - Homepage HTML dashboard
    POST /predict     - HTML form prediction endpoint
    POST /api/predict - JSON REST API prediction endpoint
    GET  /health      - Application & model health check
    GET  /api/info    - Model features, validation bounds, and supported classes
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import BadRequest, HTTPException

ROOT_DIR = Path(__file__).resolve().parent
MODEL_PATH = Path(os.getenv("MODEL_PATH", str(ROOT_DIR / "model" / "iris_model.joblib")))
METADATA_PATH = Path(os.getenv("METADATA_PATH", str(ROOT_DIR / "model" / "model_metadata.json")))

FEATURE_SPECS: list[dict[str, Any]] = [
    {
        "key": "sepal_length",
        "model_column": "sepal length (cm)",
        "label": "Sepal Length",
        "unit": "cm",
        "min": 0.1,
        "max": 20.0,
        "typical_range": "4.3 – 7.9 cm",
        "placeholder": "e.g., 5.1",
    },
    {
        "key": "sepal_width",
        "model_column": "sepal width (cm)",
        "label": "Sepal Width",
        "unit": "cm",
        "min": 0.1,
        "max": 15.0,
        "typical_range": "2.0 – 4.4 cm",
        "placeholder": "e.g., 3.5",
    },
    {
        "key": "petal_length",
        "model_column": "petal length (cm)",
        "label": "Petal Length",
        "unit": "cm",
        "min": 0.1,
        "max": 20.0,
        "typical_range": "1.0 – 6.9 cm",
        "placeholder": "e.g., 1.4",
    },
    {
        "key": "petal_width",
        "model_column": "petal width (cm)",
        "label": "Petal Width",
        "unit": "cm",
        "min": 0.1,
        "max": 10.0,
        "typical_range": "0.1 – 2.5 cm",
        "placeholder": "e.g., 0.2",
    },
]

SPECIES_DETAILS: dict[str, dict[str, str]] = {
    "setosa": {
        "display_name": "Iris Setosa",
        "summary": "Compact flower with distinctly short, narrow petals and relatively wide sepals. Linearly separable from the other two species in the classic Iris dataset.",
        "typical": "Petal length typically 1.0 – 1.9 cm",
        "image": "images/iris_setosa.jpg",
    },
    "versicolor": {
        "display_name": "Iris Versicolor",
        "summary": "Medium-sized blue flag iris displaying balanced petal and sepal proportions. Overlaps slightly near the boundary with Iris Virginica.",
        "typical": "Petal length typically 3.0 – 5.1 cm",
        "image": "images/iris_versicolor.jpg",
    },
    "virginica": {
        "display_name": "Iris Virginica",
        "summary": "Largest species among the three classes, characterized by long, broad petals and tall stems with deep violet-purple coloration.",
        "typical": "Petal length typically 4.5 – 6.9 cm",
        "image": "images/iris_virginica.jpg",
    },
}

DEFAULT_CLASSES = ["setosa", "versicolor", "virginica"]


def _resolve_artifact_path(env_key: str, default_rel: str) -> Path:
    """Resolve artifact paths relative to ROOT_DIR at call time."""
    raw = os.getenv(env_key, "").strip()
    candidate = Path(raw) if raw else Path(default_rel)
    return candidate if candidate.is_absolute() else (ROOT_DIR / candidate)


def load_model_artifacts() -> tuple[Any | None, dict[str, Any]]:
    """Load the serialized Joblib pipeline and optional metadata JSON."""
    model_path = _resolve_artifact_path("MODEL_PATH", "model/iris_model.joblib")
    metadata_path = _resolve_artifact_path("METADATA_PATH", "model/model_metadata.json")

    metadata: dict[str, Any] = {}
    if metadata_path.exists():
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except Exception:
            metadata = {}

    if not model_path.exists():
        return None, metadata

    try:
        model = joblib.load(model_path)
        return model, metadata
    except Exception:
        return None, metadata


def validate_measurements(raw_data: dict[str, Any]) -> tuple[dict[str, float] | None, list[str]]:
    """
    Validate all four Iris flower measurements strictly.
    Rejects missing keys, booleans, non-numeric values, NaN/Inf,
    zero/negative numbers, and physically unreasonable values.
    """
    errors: list[str] = []
    cleaned: dict[str, float] = {}

    for spec in FEATURE_SPECS:
        key = spec["key"]
        label = spec["label"]
        min_val = spec["min"]
        max_val = spec["max"]

        if key not in raw_data:
            errors.append(f"Missing required measurement: '{key}' ({label}).")
            continue

        raw_val = raw_data[key]
        if raw_val is None or (isinstance(raw_val, str) and raw_val.strip() == ""):
            errors.append(f"'{key}' ({label}) cannot be empty.")
            continue

        if isinstance(raw_val, bool):
            errors.append(f"'{key}' ({label}) must be a valid number, not a boolean.")
            continue

        try:
            val = float(raw_val)
        except (TypeError, ValueError, OverflowError):
            errors.append(f"'{key}' ({label}) must be a valid numeric value.")
            continue

        if not math.isfinite(val):
            errors.append(f"'{key}' ({label}) must be a finite number.")
            continue

        if val <= 0:
            errors.append(f"'{key}' ({label}) must be greater than 0 cm (received {val}).")
            continue

        if val < min_val or val > max_val:
            errors.append(
                f"'{key}' ({label}) is outside the reasonable range ({min_val}–{max_val} cm; received {val})."
            )
            continue

        cleaned[key] = round(val, 4)

    if errors:
        return None, errors
    return cleaned, []


def run_prediction(model: Any, metadata: dict[str, Any], cleaned: dict[str, float]) -> dict[str, Any]:
    """Execute prediction using the loaded Scikit-learn pipeline."""
    columns = metadata.get("feature_names") or [spec["model_column"] for spec in FEATURE_SPECS]
    row = [[cleaned[spec["key"]] for spec in FEATURE_SPECS]]
    input_df = pd.DataFrame(row, columns=columns)

    pred_index = int(model.predict(input_df)[0])
    target_names: list[str] = metadata.get("target_names") or DEFAULT_CLASSES
    species_key = target_names[pred_index] if 0 <= pred_index < len(target_names) else str(pred_index)
    display_name = SPECIES_DETAILS.get(species_key, {}).get("display_name", species_key.title())

    probabilities: dict[str, float] | None = None
    confidence: float | None = None
    if hasattr(model, "predict_proba"):
        proba_arr = model.predict_proba(input_df)[0]
        probabilities = {
            target_names[i]: round(float(proba_arr[i]), 4)
            for i in range(min(len(target_names), len(proba_arr)))
        }
        confidence = round(float(max(proba_arr)), 4)

    species_info = SPECIES_DETAILS.get(species_key, {})
    return {
        "predicted_class_index": pred_index,
        "species_key": species_key,
        "predicted_species": display_name,
        "confidence": confidence,
        "confidence_percent": round(confidence * 100, 2) if confidence is not None else None,
        "probabilities": probabilities,
        "probabilities_percent": (
            {SPECIES_DETAILS.get(k, {}).get("display_name", k.title()): round(v * 100, 2) for k, v in probabilities.items()}
            if probabilities
            else None
        ),
        "message": (
            f"Predicted species: {display_name}"
            + (f" with {confidence * 100:.2f}% model probability." if confidence is not None else ".")
        ),
        "species_summary": species_info.get("summary", ""),
        "species_image": species_info.get("image", "images/iris_setosa.jpg"),
        "submitted_measurements": cleaned,
    }


def create_app() -> Flask:
    """Application factory for clean testing and Gunicorn deployment."""
    application = Flask(__name__)
    application.json.sort_keys = False
    application.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024  # 1 MB safety limit

    model, metadata = load_model_artifacts()
    application.config["IRIS_MODEL"] = model
    application.config["IRIS_METADATA"] = metadata

    def get_model() -> Any | None:
        return application.config.get("IRIS_MODEL")

    def get_metadata() -> dict[str, Any]:
        return application.config.get("IRIS_METADATA") or {}

    @application.route("/", methods=["GET"])
    def home() -> str:
        return render_template(
            "index.html",
            features=FEATURE_SPECS,
            species_details=SPECIES_DETAILS,
            metadata=get_metadata(),
            model_loaded=get_model() is not None,
            prediction=None,
            error_messages=[],
            form_values={},
        )

    @application.route("/predict", methods=["POST"])
    def predict_form() -> tuple[str, int]:
        active_model = get_model()
        active_meta = get_metadata()
        form_values = {spec["key"]: request.form.get(spec["key"], "").strip() for spec in FEATURE_SPECS}

        if active_model is None:
            return (
                render_template(
                    "index.html",
                    features=FEATURE_SPECS,
                    species_details=SPECIES_DETAILS,
                    metadata=active_meta,
                    model_loaded=False,
                    prediction=None,
                    error_messages=[
                        "The trained model file (model/iris_model.joblib) is not loaded yet. Run 'python train_model.py' first and restart the server."
                    ],
                    form_values=form_values,
                ),
                503,
            )

        cleaned, errors = validate_measurements(form_values)
        if errors or cleaned is None:
            return (
                render_template(
                    "index.html",
                    features=FEATURE_SPECS,
                    species_details=SPECIES_DETAILS,
                    metadata=active_meta,
                    model_loaded=True,
                    prediction=None,
                    error_messages=errors,
                    form_values=form_values,
                ),
                400,
            )

        try:
            result = run_prediction(active_model, active_meta, cleaned)
            return (
                render_template(
                    "index.html",
                    features=FEATURE_SPECS,
                    species_details=SPECIES_DETAILS,
                    metadata=active_meta,
                    model_loaded=True,
                    prediction=result,
                    error_messages=[],
                    form_values=form_values,
                ),
                200,
            )
        except Exception:
            application.logger.exception("Prediction failed during HTML form request")
            return (
                render_template(
                    "index.html",
                    features=FEATURE_SPECS,
                    species_details=SPECIES_DETAILS,
                    metadata=active_meta,
                    model_loaded=True,
                    prediction=None,
                    error_messages=["An unexpected error occurred while generating the prediction. Please verify your inputs and try again."],
                    form_values=form_values,
                ),
                500,
            )

    @application.route("/api/predict", methods=["POST"])
    def predict_api():
        active_model = get_model()
        active_meta = get_metadata()

        if active_model is None:
            return (
                jsonify(
                    {
                        "error": "Model Unavailable",
                        "message": "Trained model file (model/iris_model.joblib) is not loaded. Run train_model.py first.",
                    }
                ),
                503,
            )

        if not request.is_json:
            return (
                jsonify(
                    {
                        "error": "Unsupported Media Type",
                        "message": "Request Content-Type must be application/json with a valid JSON body.",
                    }
                ),
                415,
            )

        try:
            payload = request.get_json(silent=False)
        except BadRequest:
            return (
                jsonify(
                    {
                        "error": "Malformed JSON",
                        "message": "The request body could not be parsed as valid JSON.",
                    }
                ),
                400,
            )

        if not isinstance(payload, dict):
            return (
                jsonify(
                    {
                        "error": "Invalid Request Format",
                        "message": "JSON payload must be an object containing sepal_length, sepal_width, petal_length, and petal_width.",
                    }
                ),
                400,
            )

        cleaned, errors = validate_measurements(payload)
        if errors or cleaned is None:
            return (
                jsonify(
                    {
                        "error": "Validation Error",
                        "message": "One or more input measurements are invalid.",
                        "details": errors,
                    }
                ),
                400,
            )

        try:
            result = run_prediction(active_model, active_meta, cleaned)
            return (
                jsonify(
                    {
                        "status": "success",
                        "predicted_species": result["predicted_species"],
                        "species_key": result["species_key"],
                        "predicted_class_index": result["predicted_class_index"],
                        "confidence": result["confidence"],
                        "confidence_percent": result["confidence_percent"],
                        "probabilities": result["probabilities"],
                        "message": result["message"],
                        "submitted_measurements": result["submitted_measurements"],
                        "model": {
                            "name": active_meta.get("model_name", "Iris Classifier Pipeline"),
                            "version": active_meta.get("model_version", "1.0.0"),
                        },
                    }
                ),
                200,
            )
        except Exception:
            application.logger.exception("Prediction failed during API request")
            return (
                jsonify(
                    {
                        "error": "Prediction Error",
                        "message": "Unable to complete prediction due to an internal error.",
                    }
                ),
                500,
            )

    @application.route("/health", methods=["GET"])
    def health():
        active_model = get_model()
        active_meta = get_metadata()
        loaded = active_model is not None
        status_code = 200 if loaded else 503
        return (
            jsonify(
                {
                    "status": "healthy" if loaded else "degraded",
                    "model_loaded": loaded,
                    "model_name": active_meta.get("model_name", "Not loaded"),
                    "model_version": active_meta.get("model_version", "unknown"),
                }
            ),
            status_code,
        )

    @application.route("/api/info", methods=["GET"])
    def api_info():
        active_meta = get_metadata()
        return (
            jsonify(
                {
                    "application": "Iris Flower Species Prediction System",
                    "organization": "YuvaIntern Week 4 Capstone",
                    "model_loaded": get_model() is not None,
                    "model_name": active_meta.get("model_name", "Pending training"),
                    "model_version": active_meta.get("model_version", "1.0.0"),
                    "training_date_utc": active_meta.get("training_date_utc"),
                    "features": [
                        {
                            "name": spec["key"],
                            "label": spec["label"],
                            "unit": spec["unit"],
                            "min_cm": spec["min"],
                            "max_cm": spec["max"],
                            "typical_range": spec["typical_range"],
                        }
                        for spec in FEATURE_SPECS
                    ],
                    "supported_classes": [
                        {
                            "key": key,
                            "display_name": info["display_name"],
                            "description": info["summary"],
                        }
                        for key, info in SPECIES_DETAILS.items()
                    ],
                    "endpoints": {
                        "GET /": "Web application homepage",
                        "POST /predict": "HTML form prediction",
                        "POST /api/predict": "JSON prediction API",
                        "GET /health": "Service and model health check",
                        "GET /api/info": "Model feature and class specification",
                    },
                }
            ),
            200,
        )

    @application.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        if request.path.startswith("/api/") or request.path == "/health":
            return (
                jsonify(
                    {
                        "error": err.name,
                        "message": err.description or "The requested operation could not be completed.",
                    }
                ),
                err.code or 500,
            )
        return (
            render_template(
                "index.html",
                features=FEATURE_SPECS,
                species_details=SPECIES_DETAILS,
                metadata=get_metadata(),
                model_loaded=get_model() is not None,
                prediction=None,
                error_messages=[f"{err.code} {err.name}: {err.description}"],
                form_values={},
            ),
            err.code or 500,
        )

    @application.errorhandler(Exception)
    def handle_unexpected_exception(_err: Exception):
        application.logger.exception("Unhandled application exception")
        if request.path.startswith("/api/") or request.path == "/health":
            return jsonify({"error": "Internal Server Error", "message": "An unexpected server error occurred."}), 500
        return (
            render_template(
                "index.html",
                features=FEATURE_SPECS,
                species_details=SPECIES_DETAILS,
                metadata=get_metadata(),
                model_loaded=get_model() is not None,
                prediction=None,
                error_messages=["An unexpected server error occurred. Please try again."],
                form_values={},
            ),
            500,
        )

    return application


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug_mode)

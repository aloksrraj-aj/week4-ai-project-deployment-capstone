"""
test_api.py
Automated API test suite for the Iris Flower Species Prediction System.
Executes against either the Flask test client (default) or a live URL via API_BASE_URL.

Usage:
    python test_api.py
    API_BASE_URL=https://your-app.onrender.com python test_api.py
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
OUTPUTS_DIR = ROOT_DIR / "outputs"
RESULTS_PATH = OUTPUTS_DIR / "api_test_results.txt"


def execute_http_request(
    base_url: str,
    method: str,
    path: str,
    json_payload: dict[str, Any] | None = None,
    raw_data: str | None = None,
    content_type: str = "application/json",
) -> tuple[int, dict[str, Any]]:
    """Execute a real HTTP request against a deployed URL using Python stdlib."""
    url = f"{base_url.rstrip('/')}{path}"
    data_bytes: bytes | None = None
    headers: dict[str, str] = {}

    if json_payload is not None:
        data_bytes = json.dumps(json_payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    elif raw_data is not None:
        data_bytes = raw_data.encode("utf-8")
        headers["Content-Type"] = content_type

    req = urllib.request.Request(url, data=data_bytes, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw_body = resp.read().decode("utf-8", errors="replace")
            status = resp.getcode()
    except urllib.error.HTTPError as err:
        raw_body = err.read().decode("utf-8", errors="replace")
        status = err.code
    except (urllib.error.URLError, TimeoutError, OSError) as err:
        return 0, {"error": "Connection Error", "message": str(err)}

    try:
        body = json.loads(raw_body) if raw_body else {}
    except json.JSONDecodeError:
        body = {"raw_text": raw_body[:300]}
    return status, body


def run_test_cases() -> tuple[list[dict[str, Any]], int, int]:
    """Run all required API checks against either API_BASE_URL or Flask test_client()."""
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    base_url = os.getenv("API_BASE_URL", "").strip()
    if base_url:
        client = None
    else:
        from app import create_app

        client = create_app().test_client()

    cases: list[dict[str, Any]] = [
        {
            "id": "T1",
            "name": "Health Endpoint (GET /health)",
            "method": "GET",
            "path": "/health",
            "expected_status": 200,
            "assert_fn": lambda body: body.get("status") == "healthy" and body.get("model_loaded") is True,
        },
        {
            "id": "T2",
            "name": "Model Info Endpoint (GET /api/info)",
            "method": "GET",
            "path": "/api/info",
            "expected_status": 200,
            "assert_fn": lambda body: len(body.get("features", [])) == 4 and len(body.get("supported_classes", [])) == 3,
        },
        {
            "id": "T3",
            "name": "Valid JSON Prediction — Typical Iris Setosa",
            "method": "POST",
            "path": "/api/predict",
            "json": {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},
            "expected_status": 200,
            "assert_fn": lambda body: body.get("species_key") == "setosa" and "probabilities" in body,
        },
        {
            "id": "T4",
            "name": "Valid JSON Prediction — Typical Iris Versicolor",
            "method": "POST",
            "path": "/api/predict",
            "json": {"sepal_length": 5.9, "sepal_width": 3.0, "petal_length": 4.2, "petal_width": 1.5},
            "expected_status": 200,
            "assert_fn": lambda body: body.get("species_key") in {"versicolor", "virginica"} and body.get("confidence", 0) > 0,
        },
        {
            "id": "T5",
            "name": "Missing Feature (petal_width omitted)",
            "method": "POST",
            "path": "/api/predict",
            "json": {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4},
            "expected_status": 400,
            "assert_fn": lambda body: body.get("error") == "Validation Error",
        },
        {
            "id": "T6",
            "name": "Invalid String Input (sepal_length='abc')",
            "method": "POST",
            "path": "/api/predict",
            "json": {"sepal_length": "abc", "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},
            "expected_status": 400,
            "assert_fn": lambda body: body.get("error") == "Validation Error",
        },
        {
            "id": "T7",
            "name": "Negative Measurement (petal_length=-2.0)",
            "method": "POST",
            "path": "/api/predict",
            "json": {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": -2.0, "petal_width": 0.2},
            "expected_status": 400,
            "assert_fn": lambda body: body.get("error") == "Validation Error",
        },
        {
            "id": "T8",
            "name": "Unreasonable Out-of-Range Input (sepal_length=99.0)",
            "method": "POST",
            "path": "/api/predict",
            "json": {"sepal_length": 99.0, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},
            "expected_status": 400,
            "assert_fn": lambda body: body.get("error") == "Validation Error",
        },
        {
            "id": "T9",
            "name": "Invalid Request Format (JSON array instead of object)",
            "method": "POST",
            "path": "/api/predict",
            "raw_data": json.dumps([5.1, 3.5, 1.4, 0.2]),
            "content_type": "application/json",
            "expected_status": 400,
            "assert_fn": lambda body: body.get("error") == "Invalid Request Format",
        },
        {
            "id": "T10",
            "name": "Unsupported Content-Type (plain text body)",
            "method": "POST",
            "path": "/api/predict",
            "raw_data": "sepal_length=5.1",
            "content_type": "text/plain",
            "expected_status": 415,
            "assert_fn": lambda body: body.get("error") == "Unsupported Media Type",
        },
        {
            "id": "T11",
            "name": "Malformed JSON Body",
            "method": "POST",
            "path": "/api/predict",
            "raw_data": '{"sepal_length": 5.1, ',
            "content_type": "application/json",
            "expected_status": 400,
            "assert_fn": lambda body: body.get("error") == "Malformed JSON",
        },
        {
            "id": "T12",
            "name": "Unknown API Endpoint Returns JSON 404 (No Traceback)",
            "method": "GET",
            "path": "/api/does-not-exist",
            "expected_status": 404,
            "assert_fn": lambda body: "error" in body and "Traceback" not in json.dumps(body),
        },
    ]

    results: list[dict[str, Any]] = []
    passed = 0
    failed = 0

    for case in cases:
        if base_url:
            status_code, body = execute_http_request(
                base_url=base_url,
                method=case["method"],
                path=case["path"],
                json_payload=case.get("json"),
                raw_data=case.get("raw_data"),
                content_type=case.get("content_type", "application/json"),
            )
        else:
            assert client is not None
            if case["method"] == "GET":
                resp = client.get(case["path"])
            elif "raw_data" in case:
                resp = client.post(
                    case["path"],
                    data=case["raw_data"],
                    content_type=case.get("content_type", "application/json"),
                )
            else:
                resp = client.post(case["path"], json=case["json"])

            status_code = resp.status_code
            try:
                body = resp.get_json() or {}
            except Exception:
                body = {"raw_text": resp.get_data(as_text=True)}

        status_ok = status_code == case["expected_status"]
        body_ok = bool(case["assert_fn"](body))
        ok = status_ok and body_ok

        if ok:
            passed += 1
        else:
            failed += 1

        results.append(
            {
                "id": case["id"],
                "name": case["name"],
                "method": case["method"],
                "path": case["path"],
                "request_payload": case.get("json", case.get("raw_data", None)),
                "expected_status": case["expected_status"],
                "actual_status": status_code,
                "response_body": body,
                "result": "PASS" if ok else "FAIL",
            }
        )

    return results, passed, failed


def save_report(results: list[dict[str, Any]], passed: int, failed: int) -> None:
    """Write human-readable API test evidence to outputs/api_test_results.txt."""
    total = passed + failed
    target = os.getenv("API_BASE_URL", "").strip() or "Flask built-in test_client()"
    lines = [
        "IRIS FLOWER SPECIES PREDICTION SYSTEM — API TEST RESULTS",
        "=" * 68,
        f"Executed UTC: {datetime.now(timezone.utc).isoformat()}",
        f"Total Tests:  {total}",
        f"Passed:       {passed}",
        f"Failed:       {failed}",
        f"Target:       {target}",
        "=" * 68,
        "",
    ]

    for r in results:
        lines.append(f"[{r['result']}] {r['id']}: {r['name']}")
        lines.append(f"  Request:  {r['method']} {r['path']}")
        if r["request_payload"] is not None:
            lines.append(f"  Payload:  {json.dumps(r['request_payload']) if isinstance(r['request_payload'], dict) else r['request_payload']}")
        lines.append(f"  Status:   Expected {r['expected_status']} | Actual {r['actual_status']}")
        lines.append(f"  Response: {json.dumps(r['response_body'])}")
        lines.append("")

    RESULTS_PATH.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"Saved API test results to: {RESULTS_PATH}")


if __name__ == "__main__":
    test_results, num_passed, num_failed = run_test_cases()
    save_report(test_results, num_passed, num_failed)
    if num_failed > 0:
        raise SystemExit(1)

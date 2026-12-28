#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "========================================================================"
echo "  Iris Flower Species Prediction System - Automated Setup & Evidence Run"
echo "========================================================================"

if [ ! -f ".venv/bin/python" ]; then
  echo "[1/7] Creating virtual environment (.venv)..."
  python3 -m venv .venv
else
  echo "[1/7] Using existing virtual environment (.venv)..."
fi

source .venv/bin/activate

echo "[2/7] Installing dependencies..."
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "[3/7] Running train_model.py..."
python train_model.py

echo "[4/7] Running test_api.py..."
python test_api.py

echo "[5/7] Running pytest..."
python -m pytest -v | tee outputs/pytest_results.txt

echo "[6/7] Generating Word report..."
python generate_report.py

echo "[7/7] Generating PowerPoint presentation and docs..."
python generate_presentation.py
python generate_docs.py

echo ""
echo "ALL STEPS COMPLETED! Start the Flask server with:"
echo "  source .venv/bin/activate && python app.py"

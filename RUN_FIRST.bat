@echo off
setlocal enabledelayedexpansion

echo ========================================================================
echo   Iris Flower Species Prediction System - Automated Setup & Evidence Run
echo   YuvaIntern Week 4 AI Capstone Project
echo ========================================================================
echo.

cd /d "%~dp0"

REM 1. Create virtual environment if it does not exist
if not exist ".venv\Scripts\python.exe" (
    echo [1/7] Creating Python virtual environment ^(.venv^)...
    python -m venv .venv
    if errorlevel 1 (
        echo ERROR: Could not create virtual environment. Install Python 3.11+ and check "Add Python to PATH".
        pause
        exit /b 1
    )
) else (
    echo [1/7] Using existing virtual environment ^(.venv^)...
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

REM 2. Upgrade pip and install requirements
echo.
echo [2/7] Installing Python dependencies from requirements.txt...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Dependency installation failed. Check your internet connection and Python version.
    pause
    exit /b 1
)

REM 3. Train, cross-validate, tune, evaluate, plot, and serialize model
echo.
echo [3/7] Running train_model.py ^(training, 5-fold CV, GridSearchCV, charts, Joblib export^)...
python train_model.py
if errorlevel 1 (
    echo ERROR: train_model.py failed. Review the error message above.
    pause
    exit /b 1
)

REM 4. Run automated API tests
echo.
echo [4/7] Running test_api.py ^(12 REST API checks saved to outputs\api_test_results.txt^)...
python test_api.py
if errorlevel 1 (
    echo ERROR: One or more API tests failed. Review outputs\api_test_results.txt.
    pause
    exit /b 1
)

REM 5. Run pytest suite and save evidence log
echo.
echo [5/7] Running pytest test suite ^(saved to outputs\pytest_results.txt^)...
python -m pytest -v > outputs\pytest_results.txt 2>&1
set "PYTEST_EXIT=!ERRORLEVEL!"
type outputs\pytest_results.txt
if not "!PYTEST_EXIT!"=="0" (
    echo ERROR: One or more pytest tests failed. Review outputs\pytest_results.txt.
    pause
    exit /b 1
)

REM 6. Generate final Word report with REAL computed numbers and charts
echo.
echo [6/7] Generating final Word report ^(report\Week4_Capstone_Report.docx^)...
python generate_report.py
if errorlevel 1 (
    echo ERROR: generate_report.py failed.
    pause
    exit /b 1
)

REM 7. Generate final PowerPoint deck and docs
echo.
echo [7/7] Generating PowerPoint presentation and docs...
python generate_presentation.py
if errorlevel 1 (
    echo ERROR: generate_presentation.py failed.
    pause
    exit /b 1
)
python generate_docs.py
if errorlevel 1 (
    echo ERROR: generate_docs.py failed.
    pause
    exit /b 1
)

echo.
echo ========================================================================
echo   ALL STEPS COMPLETED SUCCESSFULLY!
echo   - Model saved:       model\iris_model.joblib
echo   - Report updated:    report\Week4_Capstone_Report.docx
echo   - Slides updated:    presentation\Week4_Capstone_Presentation.pptx
echo   - API test log:      outputs\api_test_results.txt
echo   - Pytest log:        outputs\pytest_results.txt
echo.
echo   To start the Flask web app locally, run:
echo       .venv\Scripts\activate.bat ^&^& python app.py
echo   Then open: http://127.0.0.1:5000
echo ========================================================================
pause

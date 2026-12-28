# Screenshot Capture Instructions

After running `RUN_FIRST.bat` (or `python train_model.py` + `python app.py`) and deploying to Render, capture these screenshots and insert them into `report/Week4_Capstone_Report.docx` and Slide 10 of `presentation/Week4_Capstone_Presentation.pptx`:

1. **`01_training_terminal.png`** — Terminal output showing `python train_model.py` completing with CV fold scores, best `GridSearchCV` parameters, test metrics, and `Verification PASSED: True`.
2. **`02_pytest_api_tests.png`** — Terminal showing `python test_api.py` (12/12 PASS) and `pytest -v` passing.
3. **`03_flask_homepage.png`** — Browser screenshot of `http://127.0.0.1:5000` showing the clean homepage with four input fields.
4. **`04_prediction_setosa.png`** — Screenshot after clicking **Typical Setosa** and **Predict Species**, showing predicted species, probability bars, and submitted measurements.
5. **`05_prediction_validation_error.png`** — Screenshot showing a rejected invalid input (e.g., `-2.0` or empty field) with the red validation error banner.
6. **`06_health_json.png`** — Browser screenshot of `/health` showing `"status": "healthy"` and `"model_loaded": true`.
7. **`07_github_repository.png`** — Screenshot of your GitHub repository showing `app.py`, `train_model.py`, `Procfile`, `requirements.txt`, and `model/iris_model.joblib`.
8. **`08_render_live_deployment.png`** — Screenshot of Render dashboard showing **Live** status alongside the public HTTPS URL (only after actual deployment succeeds).

Save all PNG files inside this `screenshots/` folder so your submission stays organized.

# QUALITY_CHECKLIST.md — Honest Verification Audit

Status Legend:
- **PASS**: Actually verified in the generation environment.
- **NOT TESTED**: Requires Python ML packages (`scikit-learn`, `flask`, `pytest`, etc.) not installed in the generator sandbox. Run `RUN_FIRST.bat` locally to execute and verify.
- **PENDING**: Requires manual action by the student (screenshots, GitHub upload, Render deployment, final portal upload).
- **FAIL**: A real defect exists.

| # | Check Item | Status | Notes |
| :- | :--- | :--- | :--- |
| 1 | All required Python files exist (`app.py`, `train_model.py`, `test_api.py`, `tests/test_app.py`, `generate_report.py`, `generate_presentation.py`, `generate_docs.py`) | PASS | Created under `Week4_AI_Capstone/` |
| 2 | Python syntax verified with `python3 -m py_compile` | PASS | Verified zero syntax errors across all 7 `.py` files |
| 3 | Dependencies listed in `requirements.txt` | PASS | Flask, Gunicorn, scikit-learn, pandas, numpy, matplotlib, seaborn, joblib, python-docx, python-pptx, pytest |
| 4 | Data leakage avoided (Scaler inside `Pipeline`, fit only on train folds) | PASS | Reviewed in `train_model.py` |
| 5 | Model training script execution (`train_model.py`) | NOT TESTED | Run `RUN_FIRST.bat` locally (ML packages unavailable in sandbox) |
| 6 | Model serialization & reload check (`model/iris_model.joblib`) | NOT TESTED | Generated & verified automatically by `train_model.py` |
| 7 | CSV, JSON, TXT, PNG outputs generated | NOT TESTED | Generated automatically by `train_model.py` and `test_api.py` |
| 8 | Flask app routes & strict input validation implemented | PASS | `/`, `/predict`, `/api/predict`, `/health`, `/api/info` |
| 9 | HTML/CSS/JS frontend complete with local Iris photography | PASS | Zero hardcoded predictions; calls `/api/predict` |
| 10 | `test_api.py` (12 checks) and `tests/test_app.py` execution | NOT TESTED | Executed automatically inside `RUN_FIRST.bat`; logs saved to `outputs/api_test_results.txt` and `outputs/pytest_results.txt` |
| 11 | Downloadable valid Word report (`Week4_Capstone_Report.docx`) | PASS | Valid OOXML `.docx` draft template built; auto-rebuilt with real numbers by `generate_report.py` |
| 12 | Downloadable valid PowerPoint (`Week4_Capstone_Presentation.pptx`) | PASS | Valid OOXML `.pptx` draft deck (12 slides) built; auto-rebuilt with real charts by `generate_presentation.py` |
| 13 | Beginner guide (`beginner_guide.docx`) & 35 Viva Q&A (`viva_questions.docx`) | PASS | Valid OOXML `.docx` files included |
| 14 | `README.md`, `.gitignore`, `.env.example`, `Procfile` present | PASS | `.gitignore` intentionally keeps `model/iris_model.joblib` |
| 15 | `Week4_Capstone_Project.zip` integrity verified | PASS | Real JSZip archive with exact folder tree & bundled images |
| 16 | Zero fake metrics or placeholder success claims | PASS | No fabricated accuracies, confusion counts, or Render URLs |
| 17 | Live evidence screenshots captured | PENDING | Follow `screenshots/screenshot_instructions.md` after running locally |
| 18 | GitHub repository upload | PENDING | Upload extracted `Week4_AI_Capstone/` contents (after running `RUN_FIRST.bat`) |
| 19 | Render cloud deployment & public URL verification | PENDING | Configure Build `pip install -r requirements.txt` & Start `gunicorn app:app` |
| 20 | Final YuvaIntern portal submission | PENDING | Upload regenerated final Word report, GitHub URL, Render URL, and description |

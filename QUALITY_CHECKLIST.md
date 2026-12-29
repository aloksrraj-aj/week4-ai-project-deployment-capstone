# QUALITY_CHECKLIST.md — Final Evidence-Based Verification Audit

**Project:** Iris Flower Species Prediction System  
**Programme:** YuvaIntern — Week 4 AI Project Deployment & Capstone

## Status legend

- **PASS** — supported by an execution result, screenshot or repository/deployment evidence available for this project.
- **PARTIAL** — implementation or evidence exists, but one part still needs a fresh check or stronger proof.
- **PENDING** — requires the student's final manual action.
- **FAIL** — a confirmed defect exists.

> Do not mark an item PASS merely because a file or feature was planned. Keep the evidence (test log, screenshot, repository page or live URL) with the submission.

## Verification table

| # | Check item | Status | Evidence / action |
|---:|---|---|---|
| 1 | Required application and supporting Python files are present | PASS | Project structure and repository contents were reviewed. |
| 2 | Python syntax check across the seven project scripts | PASS | Earlier `py_compile` verification reported zero syntax errors. Re-run after any code edits. |
| 3 | Runtime dependencies are declared | PASS | `requirements.txt` includes the Flask, ML, testing and document-generation dependencies used by the project. |
| 4 | Data leakage prevention | PASS | `StandardScaler` is included in the model pipeline so scaling is fitted within training folds. |
| 5 | Model training and evaluation | PASS | A trained model was used by the deployed application; recorded evaluation results are documented in the final report and README. |
| 6 | Model artefact serialization and loading | PASS | The deployed service loaded the model and served predictions. Confirm `model/iris_model.joblib` and metadata are present in the repository. |
| 7 | Evaluation outputs and charts | PARTIAL | Training/evaluation outputs were generated for the report. Confirm the expected CSV/JSON/TXT/PNG files are committed if the rubric requires them. |
| 8 | Flask routes and input validation | PASS | Homepage, prediction, health and API-info screens/endpoints were exercised; invalid values produced a validation error. |
| 9 | Frontend integration | PASS | Live homepage and prediction-result screenshots show the frontend receiving model predictions. |
| 10 | Automated pytest suite | PASS | Terminal evidence shows **24 passed**. Preserve `outputs/pytest_results.txt` and the screenshot. |
| 11 | REST API test suite (`test_api.py`) | PARTIAL | The project describes 12 API checks. Keep PASS only if `outputs/api_test_results.txt` confirms all 12 passed against the intended local/live base URL. |
| 12 | Word report | PASS | Final report prepared. Open the DOCX and PDF once to check page breaks, figures, captions and references before upload. |
| 13 | PowerPoint presentation | PARTIAL | Presentation file is part of the project deliverables. Open and review all slides; confirm charts and metrics match the final report. |
| 14 | Beginner guide and viva Q&A | PASS | Supporting documents are included in the project package; they are optional supporting materials unless the programme specifically requests them. |
| 15 | README and `.gitignore` / deployment configuration | PASS | README updated to remove the obsolete statement that model training and tests were never executed. Verify the committed README matches this final version. |
| 16 | ZIP archive integrity and folder structure | PARTIAL | Open the ZIP and confirm it extracts without errors and contains the final source, model artefact and required assets. |
| 17 | Evidence screenshots | PASS | Evidence set includes homepage, three class predictions, invalid-input validation, Render deployment, GitHub repository and automated tests. |
| 18 | GitHub repository publication | PASS | Public repository: https://github.com/aloksrraj-aj/week4-ai-project-deployment-capstone. Confirm latest README, checklist and final report are committed. |
| 19 | Render deployment | PASS | Render dashboard screenshot showed **Deploy succeeded / Live** and the app was opened publicly. Recheck the health endpoint immediately before submission because free instances can sleep or temporarily return gateway errors. |
| 20 | Final YuvaIntern portal submission | PENDING | Upload the final report and provide the repository URL, verified live URL and a concise project description. Submit only after opening each link. |

## Recorded model results

| Metric | Recorded result |
|---|---:|
| Best cross-validation macro F1 | 0.9749 |
| Held-out test accuracy | 93.33% |
| Held-out test macro precision | 93.33% |
| Held-out test macro recall | 93.33% |
| Held-out test macro F1 | 93.33% |
| Multiclass ROC-AUC (OvR) | 0.9900 |

The untuned SVM's recorded test accuracy was 96.67%, while the GridSearchCV-selected SVM's was 93.33%. The tuned model was selected on cross-validation macro F1. Do not describe the tuned model as having the highest test accuracy.

## Final checks before portal upload

1. Open the GitHub repository and confirm the latest commit contains the final `README.md`, this `QUALITY_CHECKLIST.md`, report, source code and model artefact.
2. Open the Render application. If it is waking from inactivity, wait and refresh.
3. Open `https://iris-flower-prediction-m40d.onrender.com/health`. Confirm a successful response and `model_loaded: true` (or the equivalent healthy status returned by the app).
4. Open `https://iris-flower-prediction-m40d.onrender.com/api/info`.
5. Submit one valid prediction and one invalid input to verify both normal and validation paths.
6. Confirm the 24-pass pytest log and, separately, the API test log. Do not infer API test success from pytest success.
7. Open the final Word/PDF report and presentation. Ensure no placeholders, stale claims or mismatched metrics remain.
8. Upload the requested report to the YuvaIntern portal and paste the exact repository and live deployment URLs.

## Submission links

- **GitHub:** https://github.com/aloksrraj-aj/week4-ai-project-deployment-capstone
- **Render:** https://iris-flower-prediction-m40d.onrender.com
- **Health check:** https://iris-flower-prediction-m40d.onrender.com/health
- **API information:** https://iris-flower-prediction-m40d.onrender.com/api/info

## Audit note

This checklist distinguishes evidence already seen from checks that still need confirmation. A successful Render deployment screenshot is evidence of deployment at that time; it is not a guarantee of uninterrupted availability. Likewise, 24 passing pytest tests do not prove that the separate 12-case API suite passed. Keep those claims tied to their respective logs.

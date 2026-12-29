# Iris Flower Species Prediction System

**YuvaIntern — Week 4: AI Project Deployment & Capstone**

A full-stack machine-learning application that predicts one of three Iris species—Setosa, Versicolor, or Virginica—from four flower measurements (in centimetres). The project uses Python, scikit-learn, Joblib, Flask, Gunicorn, HTML, CSS and JavaScript.

## Live project

- **Live application:** https://iris-flower-prediction-m40d.onrender.com
- **GitHub repository:** https://github.com/aloksrraj-aj/week4-ai-project-deployment-capstone
- **Health endpoint:** https://iris-flower-prediction-m40d.onrender.com/health
- **API information:** https://iris-flower-prediction-m40d.onrender.com/api/info

> Render's free instance may sleep after inactivity. The first request can take longer while it wakes up. If the site temporarily shows a gateway error, wait briefly, refresh, and check `/health`. A successful deployment status in the Render dashboard does not by itself guarantee every later request will be available, so verify the public endpoints before submission.

## Project summary

The application demonstrates a practical ML workflow:

1. Load and inspect the built-in Iris dataset.
2. Split the data into training and held-out test sets using stratification.
3. Compare Logistic Regression, Random Forest and Support Vector Machine models using stratified cross-validation.
4. Tune the SVM pipeline using `GridSearchCV` and macro F1.
5. Evaluate the selected model on the held-out test set.
6. Save the complete preprocessing-and-model pipeline with Joblib.
7. Serve predictions through a Flask web interface and JSON API.
8. Validate inputs and run automated tests.
9. Deploy the application to Render.

## Dataset

The project uses scikit-learn's built-in Iris dataset.

- 150 observations, with 50 observations per class.
- Four numerical features, measured in centimetres:
  - Sepal length
  - Sepal width
  - Petal length
  - Petal width
- Three target classes: Setosa, Versicolor and Virginica.
- The documented split is 80% training and 20% held-out testing, with stratification and `random_state=42`.

## Model evaluation

The recorded evaluation results for the submitted model are:

| Metric | Recorded result |
|---|---:|
| Best cross-validation macro F1 | 0.9749 |
| Held-out test accuracy | 93.33% |
| Held-out test macro precision | 93.33% |
| Held-out test macro recall | 93.33% |
| Held-out test macro F1 | 93.33% |
| Multiclass ROC-AUC (OvR) | 0.9900 |

The untuned SVM test accuracy was recorded as 96.67%, while the GridSearchCV-selected SVM achieved 93.33% on the held-out test set. The tuned model was selected using cross-validation macro F1, not by choosing the highest test-set score. The test set is held out for final evaluation and should not be used to tune model parameters.

*These figures describe the recorded run. If you retrain the model, update this section and the report from the newly generated output files rather than assuming the values remain unchanged.*

## Application features

- Responsive browser-based prediction interface.
- Predictions and class-probability display.
- Input validation for missing, empty, non-numeric, boolean, non-finite, non-positive and out-of-range values.
- JSON REST API.
- Health and model-metadata endpoints.
- Safe error responses without exposing stack traces.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Web application |
| `POST` | `/predict` | HTML form prediction |
| `POST` | `/api/predict` | JSON prediction |
| `GET` | `/health` | Service and model health |
| `GET` | `/api/info` | Model and feature metadata |

### Example request

Send a `POST` request to `/api/predict` with `Content-Type: application/json`:

```json
{
  "sepal_length": 5.1,
  "sepal_width": 3.5,
  "petal_length": 1.4,
  "petal_width": 0.2
}
```

Example using curl:

```bash
curl -X POST "https://iris-flower-prediction-m40d.onrender.com/api/predict" \
  -H "Content-Type: application/json" \
  -d "{\"sepal_length\":5.1,\"sepal_width\":3.5,\"petal_length\":1.4,\"petal_width\":0.2}"
```

The response contains the predicted species, confidence/probabilities, submitted measurements and model information. Exact probability values depend on the saved model artifact.

## Technology stack

- Python
- scikit-learn, NumPy, Pandas and Joblib
- Flask and Gunicorn
- HTML5, CSS3 and JavaScript
- pytest
- Matplotlib and Seaborn for evaluation visualisations

## Repository structure

```text
Week4_AI_Capstone/
├── app.py
├── train_model.py
├── test_api.py
├── requirements.txt
├── Procfile
├── RUN_FIRST.bat
├── run_first.sh
├── README.md
├── QUALITY_CHECKLIST.md
├── model/
│   ├── iris_model.joblib
│   └── model_metadata.json
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   ├── script.js
│   └── images/
├── tests/
│   └── test_app.py
├── outputs/
├── report/
├── presentation/
├── docs/
└── screenshots/
```

Some generated files (for example, evaluation charts, logs, reports and model artefacts) are produced by the training and documentation scripts. Refer to the repository for the exact committed contents.

## Run locally (Windows)

1. Install Python 3.11 or later and enable **Add Python to PATH** during installation.
2. Clone or download this repository.
3. Open a terminal in the project root.
4. Run `RUN_FIRST.bat`, if included in the checked-out project. It creates the virtual environment, installs dependencies, trains the model, runs the automated checks and regenerates supporting documents.
5. When the setup finishes, start the app if the script has not already started it:

```bash
.venv\Scripts\activate
python app.py
```

6. Open `http://127.0.0.1:5000`.

### Manual setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python train_model.py
python test_api.py
python -m pytest -v
python app.py
```

To regenerate supporting documents, run the relevant `generate_*.py` scripts included in the repository.

## Deployment on Render

The deployed service uses the repository's `requirements.txt` and the Gunicorn start command:

```bash
gunicorn app:app
```

To verify the live service, open the health endpoint and confirm that it returns a successful response and indicates that the model is loaded. Then check `/api/info` and make a valid `/api/predict` request. If the service has been idle, allow time for the free instance to wake up.

## Verification evidence

The project evidence captured for this submission includes:

- GitHub repository page.
- Render deployment success and deployment logs.
- Live application homepage.
- Successful predictions for Setosa, Versicolor and Virginica.
- Invalid-input validation response.
- Automated pytest terminal output showing **24 passed**.

Keep the original screenshots in the project's `screenshots/` folder and ensure the screenshots match the final deployed version. The API test result should be described as passing only when its saved test log confirms all expected checks.

## Limitations and future improvements

- The Iris dataset is small and is a classic educational dataset; results may vary with a different split or training configuration.
- The classifier is designed for the three Iris classes and is not an open-set flower identification system.
- Measurements outside the supported input bounds are rejected; plausible but unfamiliar flowers may still be classified as one of the known classes.
- A free hosting instance may have a cold-start delay.
- Possible future work includes model explainability, continuous integration, containerisation, batch predictions and monitoring for data drift.

## Responsible interpretation

This is an educational machine-learning demonstration, not a botanical diagnostic tool. Predictions depend on measurement quality and the training data. Do not interpret the model's confidence as a guarantee of correctness.

## Author / submission

**Project:** Iris Flower Species Prediction System  
**Programme:** YuvaIntern — Week 4 AI Project Deployment & Capstone  
**Repository:** https://github.com/aloksrraj-aj/week4-ai-project-deployment-capstone  
**Deployment:** https://iris-flower-prediction-m40d.onrender.com

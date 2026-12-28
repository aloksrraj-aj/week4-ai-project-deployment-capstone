"""
generate_docs.py
Generates:
    docs/beginner_guide.docx
    docs/viva_questions.docx (35 viva Q&A pairs)

Run:
    python generate_docs.py
"""

from __future__ import annotations

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor

ROOT_DIR = Path(__file__).resolve().parent
DOCS_DIR = ROOT_DIR / "docs"

PURPLE_RGB = RGBColor(0x4C, 0x1D, 0x95)
GREEN_RGB = RGBColor(0x16, 0x65, 0x34)
TEXT_RGB = RGBColor(0x1C, 0x19, 0x26)


def make_styled_doc(title: str, subtitle: str) -> Document:
    doc = Document()
    for s in doc.sections:
        s.top_margin = Inches(0.8)
        s.bottom_margin = Inches(0.8)
        s.left_margin = Inches(0.85)
        s.right_margin = Inches(0.85)

    p = doc.add_heading(title, level=0)
    for r in p.runs:
        r.font.color.rgb = PURPLE_RGB
        r.font.size = Pt(24)

    sp = doc.add_paragraph(subtitle)
    for r in sp.runs:
        r.font.color.rgb = GREEN_RGB
        r.font.size = Pt(11.5)
        r.bold = True
    return doc


def add_section(doc: Document, heading: str, body: str) -> None:
    h = doc.add_heading(heading, level=1)
    for r in h.runs:
        r.font.color.rgb = PURPLE_RGB
        r.font.size = Pt(14)
    p = doc.add_paragraph(body)
    p.paragraph_format.line_spacing = 1.18
    for r in p.runs:
        r.font.size = Pt(10.5)
        r.font.color.rgb = TEXT_RGB


def build_beginner_guide() -> None:
    doc = make_styled_doc(
        "Beginner's Guide to the Iris ML Capstone",
        "YuvaIntern Week 4 · Plain-English Explanation of Every Concept and File",
    )

    sections = [
        ("1. What Is Machine Learning?", "Machine learning teaches a computer to discover patterns from labeled examples rather than following hand-written if/else rules. In this project, we show the computer 120 examples of Iris flowers along with their true species names so it can predict the species of new, unseen flowers."),
        ("2. What Is the Iris Dataset?", "Collected by botanist Edgar Anderson and popularized by statistician Ronald Fisher in 1936, the Iris dataset is a classic benchmark containing 150 flower measurements split evenly across 3 species: Iris Setosa (50), Iris Versicolor (50), and Iris Virginica (50)."),
        ("3. What Do the Four Input Features Mean?", "Each flower is described by four centimeter measurements: Sepal Length (length of the outer protective leaf), Sepal Width (width of that outer leaf), Petal Length (length of the inner colored petal), and Petal Width (width of the inner petal)."),
        ("4. What Does Preprocessing Mean?", "Raw numbers often have different scales (for example, sepal length ranges roughly 4–8 cm while petal width ranges 0.1–2.5 cm). StandardScaler converts every feature to a z-score: (value - mean) / standard deviation. We place StandardScaler inside a Scikit-learn Pipeline so it learns statistics ONLY from training data, preventing data leakage."),
        ("5. What Are Training and Testing?", "We hide 20% of the data (30 flowers) as a final exam before doing any modeling. The remaining 80% (120 flowers) are used to train and tune models. Stratified splitting keeps exactly 10 flowers of each species in the test exam."),
        ("6. What Does Each Algorithm Do?", "Logistic Regression draws straight linear boundaries between species using probabilities. Random Forest builds 100 decision trees and takes a majority vote. Support Vector Machine (SVM) finds the widest possible safety margin separating classes and can curve boundaries using kernels like RBF."),
        ("7. What Is Stratified 5-Fold Cross-Validation?", "Instead of judging a model on a single split of the 120 training flowers, we cut them into 5 balanced folds of 24 flowers. We train on 4 folds and validate on the 5th, repeating 5 times so every flower is validated once. The average and standard deviation show stability."),
        ("8. What Is Hyperparameter Tuning?", "Hyperparameters are settings you choose before training (like SVM's C, kernel, and gamma). GridSearchCV systematically tries every combination in a grid using cross-validation and picks the one with the highest F1 macro score."),
        ("9. What Does Joblib Do?", "Training happens once via train_model.py. Joblib saves the trained Pipeline (both StandardScaler and tuned SVM together) into model/iris_model.joblib so the web app can load it instantly without retraining."),
        ("10. What Does Flask Do?", "Flask is a lightweight Python web framework that listens for browser and API requests, validates user inputs, asks the loaded Joblib model for a prediction, and sends back either an HTML webpage or a JSON response."),
        ("11. What Is a REST API?", "An API (Application Programming Interface) lets other software talk directly to your model using structured JSON data over HTTP—for example POST /api/predict returns machine-readable species and probability values."),
        ("12. How Does Cloud Deployment Work?", "You upload the project folder to GitHub and connect it to Render. Render runs 'pip install -r requirements.txt' and launches your Flask app with Gunicorn ('gunicorn app:app'), giving you a public HTTPS website URL."),
        ("13. How the Complete Project Operates", "Step 1: train_model.py trains, validates, tunes, plots, and saves model/iris_model.joblib. Step 2: test_api.py and pytest verify correctness. Step 3: app.py loads the model and serves predictions. Step 4: generate_report.py and generate_presentation.py package your real evidence into Word and PowerPoint."),
    ]
    for h, b in sections:
        add_section(doc, h, b)

    out_path = DOCS_DIR / "beginner_guide.docx"
    doc.save(str(out_path))
    print(f"Saved: {out_path}")


def build_viva_questions() -> None:
    doc = make_styled_doc(
        "Viva Questions & Answers (35 Questions)",
        "YuvaIntern Week 4 · Iris Flower Species Prediction System",
    )

    qa_pairs = [
        ("What is the main objective of your Week 4 capstone project?", "To build, evaluate, serialize, test, and deploy an end-to-end Iris Flower Species Prediction System using Scikit-learn, Joblib, Flask, and Gunicorn."),
        ("Why did you choose the Iris dataset?", "It is a clean, well-understood 150-sample multiclass dataset with 4 numeric features and 3 balanced species, making it ideal for demonstrating rigorous ML engineering and deployment."),
        ("How many samples, features, and classes are in the dataset?", "150 samples, 4 continuous numerical features (in cm), and 3 classes (Setosa, Versicolor, Virginica) with 50 samples each."),
        ("Is this a classification or regression problem?", "Multiclass classification, because the output is one of three discrete flower species labels."),
        ("Why did you use stratify=y during train_test_split?", "To preserve the exact 1:1:1 class balance in both the 120-sample training set and the 30-sample test set."),
        ("Why did you set random_state=42?", "To make splitting, cross-validation shuffling, and model training completely reproducible across repeated runs."),
        ("What is data leakage and how did you prevent it?", "Data leakage happens when test or validation information influences training. Wrapping StandardScaler inside a Scikit-learn Pipeline ensures scaling learns only from training folds."),
        ("Why is StandardScaler important for SVM and Logistic Regression?", "Both algorithms depend on distances and margin weights; unscaled features with larger ranges would dominate the optimization."),
        ("Does Random Forest strictly require feature scaling?", "No, tree splits are scale-invariant, but keeping StandardScaler inside the Pipeline ensures consistent comparison across all three models."),
        ("What are the three models you compared?", "Logistic Regression, Random Forest Classifier, and Support Vector Machine (SVC)."),
        ("What is Stratified 5-Fold Cross-Validation?", "Splitting the 120 training samples into 5 equal class-balanced folds, training on 4 folds and validating on 1, and averaging the 5 scores."),
        ("Why report both mean and standard deviation from cross-validation?", "The mean estimates expected generalization performance, while the standard deviation measures how stable the model is across different data subsets."),
        ("What is hyperparameter tuning?", "Searching for optimal pre-training configuration values (such as C, kernel, and gamma in SVM) using cross-validation rather than the test set."),
        ("Why did you choose F1 macro as the GridSearchCV metric?", "F1 macro gives equal weight to every class by averaging per-class F1 scores, balancing precision and recall fairly across all species."),
        ("What does the C parameter control in SVM?", "C controls the penalty for misclassified training points. Small C prefers a wider simpler margin; large C penalizes errors heavily and can overfit."),
        ("What does the kernel parameter do in SVM?", "It maps input measurements into a higher-dimensional space so non-linearly separable species can be separated cleanly (e.g., linear, rbf, poly)."),
        ("What does gamma control in an RBF SVM?", "Gamma defines how far the influence of a single training sample reaches. Low gamma creates smooth boundaries; high gamma creates tight complex boundaries."),
        ("Why must we never tune hyperparameters on the test set?", "Tuning on the test set leaks test knowledge into model selection and produces overly optimistic accuracy estimates."),
        ("What is a confusion matrix?", "A table comparing actual true labels (rows) against predicted labels (columns). Diagonal cells are correct predictions; off-diagonal cells are errors."),
        ("What is the difference between precision and recall?", "Precision asks 'Of all flowers predicted as class X, how many were truly X?' Recall asks 'Of all truly X flowers, how many did the model catch?'"),
        ("What is ROC-AUC in multiclass classification?", "One-vs-Rest (OvR) ROC-AUC measures how well predicted probabilities separate each species from the other two across every threshold; 1.0 is perfect, 0.5 is random."),
        ("Why did you serialize the entire Pipeline instead of only the classifier?", "Saving both StandardScaler and SVC together guarantees live inputs receive the exact same scaling transformation used during training."),
        ("Why use Joblib instead of plain JSON for saving the model?", "JSON cannot store binary Scikit-learn estimator trees or support vectors directly, whereas Joblib efficiently serializes NumPy-backed Python pipelines."),
        ("How did you verify that Joblib serialization worked accurately?", "train_model.py reloads model/iris_model.joblib and asserts exact prediction equality and probability equivalence (atol=1e-12) against the in-memory model."),
        ("What is the difference between GET and POST endpoints in your Flask app?", "GET requests retrieve data or pages (/ , /health, /api/info). POST requests send flower measurements in a form or JSON body for inference (/predict, /api/predict)."),
        ("Why does /api/predict return HTTP 400 or 415 on bad requests?", "HTTP 400 signals invalid JSON syntax, missing fields, or invalid numeric values. HTTP 415 signals wrong Content-Type (not application/json)."),
        ("Why should a production API never expose stack traces?", "Stack traces reveal internal file paths and library versions that attackers can exploit and confuse end users."),
        ("How does your app validate user input?", "validate_measurements() rejects missing keys, empty strings, booleans, non-numeric text, NaN/Inf, zero/negative numbers, and physically unreasonable values."),
        ("Why use Gunicorn instead of Flask's built-in development server on Render?", "Flask's built-in server is single-threaded and intended for debugging only. Gunicorn is a production WSGI server built for concurrent requests and stability."),
        ("What is the purpose of the Procfile?", "It instructs platforms like Render which startup command to execute: 'web: gunicorn app:app'."),
        ("Why must model/iris_model.joblib NOT be listed in .gitignore?", "Because the cloud server loads that pre-trained artifact at startup without retraining during deployment."),
        ("What is the purpose of GET /health?", "It allows uptime monitors, test scripts, and hosting platforms to verify both the server and the ML model are loaded properly."),
        ("How do you test the application automatically?", "Using pytest (tests/test_app.py, saved to outputs/pytest_results.txt) and test_api.py for 12 end-to-end REST API checks (supporting live API_BASE_URL) saved to outputs/api_test_results.txt."),
        ("What are the main limitations of this project?", "Small dataset size (150 rows), inability to detect out-of-distribution flower species, and cold-start sleep on free-tier hosting."),
        ("How would you improve this system in a future version?", "Add SHAP explanations, Docker + GitHub Actions CI/CD, batch CSV predictions, prediction drift monitoring, and larger botanical datasets."),
    ]

    for idx, (q, a) in enumerate(qa_pairs, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        rq = p.add_run(f"Q{idx}. {q}")
        rq.bold = True
        rq.font.color.rgb = PURPLE_RGB
        rq.font.size = Pt(10.5)

        pa = doc.add_paragraph()
        pa.paragraph_format.space_after = Pt(4)
        ra = pa.add_run(f"Answer: {a}")
        ra.font.size = Pt(10)
        ra.font.color.rgb = TEXT_RGB

    out_path = DOCS_DIR / "viva_questions.docx"
    doc.save(str(out_path))
    print(f"Saved: {out_path}")


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    build_beginner_guide()
    build_viva_questions()


if __name__ == "__main__":
    main()

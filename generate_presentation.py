"""
generate_presentation.py
Generates the 12-slide PowerPoint capstone presentation:
    presentation/Week4_Capstone_Presentation.pptx

Pulls REAL evaluation metrics and charts from outputs/ after running train_model.py.
Run:
    python generate_presentation.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT_DIR = Path(__file__).resolve().parent
OUTPUTS_DIR = ROOT_DIR / "outputs"
PRES_DIR = ROOT_DIR / "presentation"
PRES_PATH = PRES_DIR / "Week4_Capstone_Presentation.pptx"

PURPLE = RGBColor(0x4C, 0x1D, 0x95)
PURPLE_LIGHT = RGBColor(0xED, 0xE9, 0xFE)
GREEN = RGBColor(0x16, 0x65, 0x34)
TEXT_DARK = RGBColor(0x1C, 0x19, 0x26)
MUTED = RGBColor(0x5C, 0x57, 0x6E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def load_metrics() -> dict[str, Any]:
    path = OUTPUTS_DIR / "evaluation_metrics.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def add_header_bar(slide, title: str, subtitle: str = "") -> None:
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.15))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PURPLE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.22), Inches(12.0), Inches(0.75))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(12)
        p2.font.color.rgb = PURPLE_LIGHT


def add_bullets(slide, items: list[str], left=0.75, top=1.6, width=11.8, height=5.2, font_size=16) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = TEXT_DARK
        p.space_after = Pt(12)


def add_footer(slide, page_num: int) -> None:
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(12.0), Inches(0.32))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = f"YuvaIntern Week 4 Capstone · Iris Flower Species Prediction System        Slide {page_num} / 12"
    p.font.size = Pt(10)
    p.font.color.rgb = MUTED
    p.alignment = PP_ALIGN.RIGHT


def main() -> None:
    PRES_DIR.mkdir(parents=True, exist_ok=True)
    metrics = load_metrics()
    has_results = bool(metrics and metrics.get("final_test_metrics"))

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = PURPLE
    bg.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(1.9), Inches(8.0), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "YUVAINTERN WEEK 4 CAPSTONE PROJECT"
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(0xA7, 0xF3, 0xD0)

    p1 = tf.add_paragraph()
    p1.text = "Iris Flower Species\nPrediction System"
    p1.font.size = Pt(42)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_before = Pt(14)

    p2 = tf.add_paragraph()
    p2.text = "End-to-End ML Pipeline, Cross-Validation, Hyperparameter Tuning,\nJoblib Serialization, Flask REST API & Cloud Deployment"
    p2.font.size = Pt(18)
    p2.font.color.rgb = PURPLE_LIGHT
    p2.space_before = Pt(18)

    hero_img = ROOT_DIR / "static" / "images" / "hero_iris_botanical.jpg"
    if hero_img.exists():
        s1.shapes.add_picture(str(hero_img), Inches(8.4), Inches(2.0), width=Inches(4.3))

    # Slide 2: Problem Statement
    s2 = prs.slides.add_slide(blank)
    add_header_bar(s2, "02. Problem Statement", "Why model deployment matters beyond notebook accuracy")
    add_bullets(s2, [
        "Manual classification of Iris species from sepal and petal dimensions is error-prone near overlapping boundaries.",
        "Standalone notebook models cannot serve end users or integrate with external applications.",
        "Naive workflows frequently suffer from data leakage when scaling before splitting data.",
        "Production systems require strict input validation, safe error handling, serialization verification, and automated tests.",
    ])
    add_footer(s2, 2)

    # Slide 3: Project Objectives
    s3 = prs.slides.add_slide(blank)
    add_header_bar(s3, "03. Project Objectives", "YuvaIntern Week 4 AI Project Deployment goals")
    add_bullets(s3, [
        "Build a complete reproducible Python ML pipeline on the Scikit-learn Iris dataset.",
        "Compare Logistic Regression, Random Forest, and Support Vector Machine using Stratified 5-Fold CV.",
        "Tune the SVM pipeline systematically using GridSearchCV scored by F1 macro.",
        "Serialize the verified pipeline with Joblib and expose HTML + JSON REST endpoints via Flask.",
        "Validate reliability with pytest, automated API tests, and Gunicorn/Render deployment configuration.",
    ])
    add_footer(s3, 3)

    # Slide 4: Dataset Overview
    s4 = prs.slides.add_slide(blank)
    add_header_bar(s4, "04. Dataset Overview", "sklearn.datasets.load_iris() — 150 balanced samples")
    add_bullets(s4, [
        "150 total flower samples across 3 balanced classes (50 samples each).",
        "4 numerical features (cm): Sepal Length, Sepal Width, Petal Length, Petal Width.",
        "Classes: Iris Setosa (0), Iris Versicolor (1), Iris Virginica (2).",
        "Checked for missing values and descriptive statistics in outputs/dataset_summary.csv.",
    ], left=0.75, top=1.6, width=5.6, font_size=15)
    eda_img = OUTPUTS_DIR / "feature_distributions.png"
    if eda_img.exists():
        s4.shapes.add_picture(str(eda_img), Inches(6.5), Inches(1.55), width=Inches(6.2))
    add_footer(s4, 4)

    # Slide 5: Data Preprocessing
    s5 = prs.slides.add_slide(blank)
    add_header_bar(s5, "05. Data Preprocessing", "Leakage-free Scikit-learn Pipeline architecture")
    add_bullets(s5, [
        "Stratified 80:20 train-test split (random_state=42): 120 training / 30 untouched test samples.",
        "StandardScaler transforms features using z = (x - μ) / σ to normalize feature scales.",
        "Scaler sits strictly inside sklearn.pipeline.Pipeline alongside the classifier.",
        "During 5-Fold CV and training, μ and σ are computed solely from training folds — zero data leakage.",
    ])
    add_footer(s5, 5)

    # Slide 6: Algorithms & Training
    s6 = prs.slides.add_slide(blank)
    add_header_bar(s6, "06. Algorithms & Model Training", "Three distinct supervised classification pipelines")
    add_bullets(s6, [
        "Logistic Regression (max_iter=1000, random_state=42): Linear multiclass probability baseline.",
        "Random Forest Classifier (n_estimators=100, random_state=42): Non-linear bagged tree ensemble.",
        "Support Vector Machine (SVC, probability=True): Margin-maximizing kernel classifier.",
        "GridSearchCV tested linear, RBF, and polynomial kernels across C and gamma using F1 macro.",
    ])
    add_footer(s6, 6)

    # Slide 7: Model Comparison
    s7 = prs.slides.add_slide(blank)
    add_header_bar(s7, "07. Model Comparison", "5-Fold CV vs Held-Out Test Performance")
    comp_img = OUTPUTS_DIR / "model_comparison.png"
    if comp_img.exists():
        s7.shapes.add_picture(str(comp_img), Inches(1.0), Inches(1.45), width=Inches(8.2))
    comp_csv = OUTPUTS_DIR / "model_comparison.csv"
    if comp_csv.exists():
        df = pd.read_csv(comp_csv)
        summary_lines = [f"{r['model']}: CV {r['cv_f1_macro_mean']:.3f} | Test F1 {r['test_f1_macro']:.3f}" for _, r in df.iterrows()]
        add_bullets(s7, summary_lines, left=9.35, top=2.0, width=3.6, font_size=12.5)
    else:
        add_bullets(s7, ["Run train_model.py to populate model comparison chart and scores."], left=0.8, top=2.2, width=11.0)
    add_footer(s7, 7)

    # Slide 8: Evaluation Metrics
    s8 = prs.slides.add_slide(blank)
    add_header_bar(s8, "08. Final Evaluation Metrics", "Confusion matrix & multiclass ROC-AUC on untouched test set")
    if has_results:
        ftm = metrics["final_test_metrics"]
        add_bullets(s8, [
            f"Best Parameters: {json.dumps(metrics['best_parameters'])}",
            f"Test Accuracy: {ftm['accuracy']*100:.2f}%  |  F1 Macro: {ftm['f1_macro']:.4f}",
            f"Precision Macro: {ftm['precision_macro']:.4f}  |  Recall Macro: {ftm['recall_macro']:.4f}",
            f"Multiclass ROC-AUC (OvR Macro): {ftm['roc_auc_ovr_macro']:.4f}",
        ], left=0.75, top=1.45, width=11.8, height=1.8, font_size=14)
    cm_img = OUTPUTS_DIR / "confusion_matrix.png"
    roc_img = OUTPUTS_DIR / "roc_curve.png"
    if cm_img.exists():
        s8.shapes.add_picture(str(cm_img), Inches(0.8), Inches(3.25), width=Inches(5.3))
    if roc_img.exists():
        s8.shapes.add_picture(str(roc_img), Inches(6.7), Inches(3.25), width=Inches(5.6))
    add_footer(s8, 8)

    # Slide 9: Serialization & Flask API
    s9 = prs.slides.add_slide(blank)
    add_header_bar(s9, "09. Serialization & Flask REST API", "Verified Joblib persistence and validated endpoints")
    add_bullets(s9, [
        "Entire Pipeline exported to model/iris_model.joblib + metadata JSON.",
        "Reload verification checks exact prediction match and probability equivalence (atol=1e-12).",
        "GET /  — Responsive web dashboard   |   POST /predict — HTML form prediction",
        "POST /api/predict — JSON inference API   |   GET /health & GET /api/info",
        "Strict input validation rejects missing, non-numeric, negative, NaN/Inf, and out-of-range inputs.",
    ])
    add_footer(s9, 9)

    # Slide 10: Web Application Visuals
    s10 = prs.slides.add_slide(blank)
    add_header_bar(s10, "10. Web Application Design", "Clean white, deep-purple & forest-green botanical UI")
    screenshots_dir = ROOT_DIR / "screenshots"
    ui_shots = [
        screenshots_dir / "03_flask_homepage.png",
        screenshots_dir / "04_prediction_setosa.png",
        screenshots_dir / "05_prediction_validation_error.png",
    ]
    existing_shots = [p for p in ui_shots if p.exists()]
    if existing_shots:
        add_bullets(s10, [
            "Responsive HTML5/CSS3/JS dashboard calling the live serialized Flask REST API.",
            "Captured screenshots embedded directly from screenshots/ (homepage, prediction, validation).",
        ], left=0.75, top=1.45, width=11.8, height=1.35, font_size=14)
        count = len(existing_shots)
        img_w = 3.7 if count == 3 else (5.6 if count == 2 else 6.6)
        start_x = 0.75 if count >= 2 else 3.35
        step_x = 4.0 if count == 3 else 6.0
        for idx, shot_p in enumerate(existing_shots):
            s10.shapes.add_picture(str(shot_p), Inches(start_x + idx * step_x), Inches(3.05), width=Inches(img_w))
    else:
        add_bullets(s10, [
            "Responsive HTML5/CSS3/JS dashboard with zero hardcoded predictions.",
            "Interactive example buttons, probability bars, submitted values readout, and inline validation.",
            "Run locally, save screenshots to screenshots/, and re-run generate_presentation.py to auto-embed them.",
        ], left=0.75, top=1.45, width=11.8, height=1.6, font_size=14)
        for idx, fname in enumerate(["iris_setosa.jpg", "iris_versicolor.jpg", "iris_virginica.jpg"]):
            img_p = ROOT_DIR / "static" / "images" / fname
            if img_p.exists():
                s10.shapes.add_picture(str(img_p), Inches(0.85 + idx * 3.95), Inches(3.3), width=Inches(3.6))
    add_footer(s10, 10)

    # Slide 11: Deployment & Testing
    s11 = prs.slides.add_slide(blank)
    add_header_bar(s11, "11. Deployment & Testing", "Quality assurance and Render hosting readiness")
    add_bullets(s11, [
        "tests/test_app.py (pytest): model loading, serialization consistency, validation, HTML & JSON routes (outputs/pytest_results.txt).",
        "test_api.py: 12 end-to-end API checks (supports live API_BASE_URL) logged to outputs/api_test_results.txt.",
        "Procfile configured for Gunicorn WSGI serving: web: gunicorn app:app",
        "Render Build: pip install -r requirements.txt  |  Start: gunicorn app:app",
        "Status: Deployment files ready — public URL pending manual Render launch.",
    ])
    add_footer(s11, 11)

    # Slide 12: Conclusion & Future Improvements
    s12 = prs.slides.add_slide(blank)
    add_header_bar(s12, "12. Conclusion & Future Improvements", "Summary and next engineering steps")
    add_bullets(s12, [
        "Delivered a complete, leakage-free, serialized, tested, and deployable Flask ML web application.",
        "Addressed evaluator feedback with concrete metrics, CV folds, GridSearchCV tuning, and worked calculations.",
        "Future scope: SHAP explainability, Docker + GitHub Actions CI/CD, batch CSV upload, and drift monitoring.",
        "Thank you! Questions welcome.",
    ])
    add_footer(s12, 12)

    prs.save(str(PRES_PATH))
    print(f"Saved PowerPoint presentation to: {PRES_PATH}")


if __name__ == "__main__":
    main()

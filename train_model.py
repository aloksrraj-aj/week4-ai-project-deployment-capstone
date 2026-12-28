"""
train_model.py
End-to-end Machine Learning training, cross-validation, hyperparameter tuning,
evaluation, visualization, and Joblib serialization pipeline for the
Iris Flower Species Prediction System (YuvaIntern Week 4 Capstone).

Run:
    python train_model.py
"""

from __future__ import annotations

import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import sklearn
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    auc,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, label_binarize
from sklearn.svm import SVC

RANDOM_STATE = 42
TEST_SIZE = 0.20
CV_FOLDS = 5
MODEL_VERSION = "1.0.0"

ROOT_DIR = Path(__file__).resolve().parent
MODEL_DIR = ROOT_DIR / "model"
OUTPUTS_DIR = ROOT_DIR / "outputs"

MODEL_PATH = MODEL_DIR / "iris_model.joblib"
METADATA_PATH = MODEL_DIR / "model_metadata.json"

FEATURE_KEY_MAP = {
    "sepal length (cm)": "sepal_length",
    "sepal width (cm)": "sepal_width",
    "petal length (cm)": "petal_length",
    "petal width (cm)": "petal_width",
}

SPECIES_DISPLAY_MAP = {
    "setosa": "Iris Setosa",
    "versicolor": "Iris Versicolor",
    "virginica": "Iris Virginica",
}

PURPLE_PRIMARY = "#4C1D95"
PURPLE_MID = "#7C3AED"
GREEN_ACCENT = "#166534"
SLATE_TEXT = "#1E293B"
SLATE_MUTED = "#64748B"


def ensure_directories() -> None:
    """Create required output and model directories."""
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def load_and_summarize_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, list[str], list[str], dict[str, Any]]:
    """Load the Scikit-learn Iris dataset and save summary statistics."""
    iris = load_iris()
    raw_feature_names = list(iris.feature_names)
    target_names = list(iris.target_names)

    df = pd.DataFrame(iris.data, columns=raw_feature_names)
    df["target"] = iris.target
    df["species"] = df["target"].map(lambda idx: target_names[idx])

    X = df[raw_feature_names].copy()
    y = df["target"].copy()

    print("=" * 72)
    print("A. DATA LOADING & EXPLORATORY SUMMARY")
    print("=" * 72)
    print(f"Dataset shape: {df.shape}")
    print(f"Feature names: {raw_feature_names}")
    print(f"Target names:  {target_names}")
    print("\nFirst five records:")
    print(df.head().to_string(index=False))
    print("\nData types:")
    print(df.dtypes.to_string())
    missing_counts = df.isna().sum()
    print("\nMissing value count:")
    print(missing_counts.to_string())
    class_dist = df["species"].value_counts().sort_index()
    print("\nClass distribution:")
    print(class_dist.to_string())

    # Save rich numerical summary CSV
    summary_rows: list[dict[str, Any]] = []
    for col in raw_feature_names:
        series = df[col]
        row: dict[str, Any] = {
            "feature": col,
            "api_key": FEATURE_KEY_MAP[col],
            "dtype": str(series.dtype),
            "count": int(series.count()),
            "missing": int(series.isna().sum()),
            "mean": round(float(series.mean()), 4),
            "std": round(float(series.std(ddof=1)), 4),
            "min": round(float(series.min()), 4),
            "q25": round(float(series.quantile(0.25)), 4),
            "median": round(float(series.median()), 4),
            "q75": round(float(series.quantile(0.75)), 4),
            "max": round(float(series.max()), 4),
        }
        for sp in target_names:
            sp_series = df.loc[df["species"] == sp, col]
            row[f"{sp}_mean"] = round(float(sp_series.mean()), 4)
            row[f"{sp}_std"] = round(float(sp_series.std(ddof=1)), 4)
        summary_rows.append(row)

    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(OUTPUTS_DIR / "dataset_summary.csv", index=False)

    dataset_info: dict[str, Any] = {
        "name": "Scikit-learn Iris Flower Dataset",
        "source": "sklearn.datasets.load_iris()",
        "total_samples": int(len(df)),
        "num_features": int(len(raw_feature_names)),
        "num_classes": int(len(target_names)),
        "samples_per_class": {k: int(v) for k, v in class_dist.items()},
        "missing_values_total": int(missing_counts.sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "first_five_records": df.head(5).to_dict(orient="records"),
        "feature_stats": summary_rows,
        "correlations_with_target": {
            col: round(float(df[col].corr(df["target"])), 4) for col in raw_feature_names
        },
    }

    # Save EDA feature distributions chart
    save_feature_distribution_plot(df, raw_feature_names, target_names)

    return df, X, y, raw_feature_names, target_names, dataset_info


def save_feature_distribution_plot(
    df: pd.DataFrame, feature_names: list[str], target_names: list[str]
) -> None:
    """Create a 2x2 boxplot chart illustrating species separation by feature."""
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5), dpi=300)
    palette = {
        target_names[0]: "#166534",
        target_names[1]: "#7C3AED",
        target_names[2]: "#4C1D95",
    }

    for ax, feature in zip(axes.flatten(), feature_names):
        sns.boxplot(
            data=df,
            x="species",
            y=feature,
            hue="species",
            palette=palette,
            legend=False,
            ax=ax,
            linewidth=1.1,
        )
        ax.set_title(feature.title(), fontsize=11, fontweight="bold", color=SLATE_TEXT, pad=8)
        ax.set_xlabel("")
        ax.set_ylabel("Measurement (cm)", fontsize=9, color=SLATE_MUTED)
        ax.tick_params(axis="x", labelsize=9)
        ax.tick_params(axis="y", labelsize=8)

    fig.suptitle(
        "Iris Dataset Feature Distributions by Species (n = 150)",
        fontsize=13,
        fontweight="bold",
        color=PURPLE_PRIMARY,
        y=0.98,
    )
    plt.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(OUTPUTS_DIR / "feature_distributions.png", dpi=300)
    plt.close(fig)


def build_candidate_pipelines() -> dict[str, Pipeline]:
    """Create Scikit-learn pipelines that prevent data leakage during CV."""
    return {
        "Logistic Regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("classifier", LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)),
            ]
        ),
        "Random Forest": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "classifier",
                    RandomForestClassifier(
                        n_estimators=100,
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "Support Vector Machine": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "classifier",
                    SVC(
                        probability=True,
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
    }


def evaluate_predictions(
    y_true: pd.Series | np.ndarray,
    y_pred: np.ndarray,
    y_proba: np.ndarray,
) -> dict[str, float]:
    """Calculate multiclass evaluation metrics on the test split."""
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision_macro": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "recall_macro": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "f1_macro": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "roc_auc_ovr_macro": round(float(roc_auc_score(y_true, y_proba, multi_class="ovr", average="macro")), 4),
    }


def save_confusion_matrix_plot(
    cm: np.ndarray,
    target_names: list[str],
    model_name: str,
) -> None:
    """Render and save a clean high-DPI confusion matrix heatmap."""
    display_labels = [SPECIES_DISPLAY_MAP.get(n, n.title()) for n in target_names]
    fig, ax = plt.subplots(figsize=(6.8, 5.4), dpi=300)
    cmap = sns.light_palette(PURPLE_PRIMARY, as_cmap=True)
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap=cmap,
        xticklabels=display_labels,
        yticklabels=display_labels,
        cbar=True,
        linewidths=0.8,
        linecolor="#FFFFFF",
        annot_kws={"size": 13, "weight": "bold"},
        ax=ax,
    )
    ax.set_xlabel("Predicted Species", fontsize=10, fontweight="bold", color=SLATE_TEXT, labelpad=10)
    ax.set_ylabel("Actual Species", fontsize=10, fontweight="bold", color=SLATE_TEXT, labelpad=10)
    ax.set_title(
        f"Confusion Matrix — {model_name}\n(Held-Out Test Set, n = {int(cm.sum())})",
        fontsize=11.5,
        fontweight="bold",
        color=PURPLE_PRIMARY,
        pad=12,
    )
    plt.tight_layout()
    fig.savefig(OUTPUTS_DIR / "confusion_matrix.png", dpi=300)
    plt.close(fig)


def save_roc_curve_plot(
    y_test: pd.Series | np.ndarray,
    y_proba: np.ndarray,
    target_names: list[str],
    model_name: str,
) -> dict[str, float]:
    """Generate multiclass One-vs-Rest ROC curves and return per-class AUCs."""
    classes = list(range(len(target_names)))
    y_bin = label_binarize(y_test, classes=classes)
    colors = [GREEN_ACCENT, PURPLE_MID, PURPLE_PRIMARY]
    class_aucs: dict[str, float] = {}

    fig, ax = plt.subplots(figsize=(7.2, 5.4), dpi=300)
    fpr_dict: dict[int, np.ndarray] = {}
    tpr_dict: dict[int, np.ndarray] = {}

    for i, sp in enumerate(target_names):
        fpr, tpr, _ = roc_curve(y_bin[:, i], y_proba[:, i])
        roc_val = auc(fpr, tpr)
        fpr_dict[i] = fpr
        tpr_dict[i] = tpr
        class_aucs[sp] = round(float(roc_val), 4)
        label_name = SPECIES_DISPLAY_MAP.get(sp, sp.title())
        ax.plot(fpr, tpr, color=colors[i % len(colors)], lw=2.2, label=f"{label_name} (AUC = {roc_val:.4f})")

    # Macro-average ROC curve
    all_fpr = np.unique(np.concatenate([fpr_dict[i] for i in classes]))
    mean_tpr = np.zeros_like(all_fpr)
    for i in classes:
        mean_tpr += np.interp(all_fpr, fpr_dict[i], tpr_dict[i])
    mean_tpr /= len(classes)
    macro_auc = auc(all_fpr, mean_tpr)
    class_aucs["macro_average_curve"] = round(float(macro_auc), 4)

    ax.plot(
        all_fpr,
        mean_tpr,
        color="#0F172A",
        linestyle="--",
        lw=2.0,
        label=f"Macro-Average (AUC = {macro_auc:.4f})",
    )
    ax.plot([0, 1], [0, 1], color="#94A3B8", linestyle=":", lw=1.2, label="Random Chance (AUC = 0.5000)")

    ax.set_xlim([-0.02, 1.02])
    ax.set_ylim([-0.02, 1.04])
    ax.set_xlabel("False Positive Rate (1 - Specificity)", fontsize=10, color=SLATE_TEXT)
    ax.set_ylabel("True Positive Rate (Sensitivity)", fontsize=10, color=SLATE_TEXT)
    ax.set_title(
        f"Multiclass ROC Curves (One-vs-Rest) — {model_name}",
        fontsize=11.5,
        fontweight="bold",
        color=PURPLE_PRIMARY,
        pad=12,
    )
    ax.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=8.8)
    ax.grid(True, linestyle="--", alpha=0.45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_DIR / "roc_curve.png", dpi=300)
    plt.close(fig)
    return class_aucs


def save_model_comparison_plot(comparison_df: pd.DataFrame) -> None:
    """Create a grouped bar chart comparing CV F1 Macro, Test Accuracy, and Test F1 Macro."""
    fig, ax = plt.subplots(figsize=(8.6, 5.2), dpi=300)
    x = np.arange(len(comparison_df))
    width = 0.25

    b1 = ax.bar(x - width, comparison_df["cv_f1_macro_mean"], width, label="5-Fold CV F1 Macro (Train)", color="#7C3AED")
    b2 = ax.bar(x, comparison_df["test_accuracy"], width, label="Test Accuracy", color="#166534")
    b3 = ax.bar(x + width, comparison_df["test_f1_macro"], width, label="Test F1 Macro", color="#4C1D95")

    for bars in (b1, b2, b3):
        for bar in bars:
            height = bar.get_height()
            ax.annotate(
                f"{height:.3f}",
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.5,
                color=SLATE_TEXT,
            )

    ax.set_ylabel("Score", fontsize=10, color=SLATE_TEXT)
    ax.set_title("Iris Classifier Comparison: Cross-Validation vs Held-Out Test Set", fontsize=11.5, fontweight="bold", color=PURPLE_PRIMARY, pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(comparison_df["model"], fontsize=9, rotation=8)
    ax.set_ylim(0.75, 1.08)
    ax.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=8.5)
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    plt.tight_layout()
    fig.savefig(OUTPUTS_DIR / "model_comparison.png", dpi=300)
    plt.close(fig)


def main() -> None:
    ensure_directories()

    # A. Load and summarize dataset
    df, X, y, feature_names, target_names, dataset_info = load_and_summarize_data()

    # B. Preprocessing: Stratified 80:20 train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    print("\n" + "=" * 72)
    print("B. TRAIN-TEST SPLIT (STRATIFIED 80:20)")
    print("=" * 72)
    print(f"Training samples: {len(X_train)} | Class counts: {y_train.value_counts().sort_index().to_dict()}")
    print(f"Testing samples:  {len(X_test)}  | Class counts: {y_test.value_counts().sort_index().to_dict()}")

    # C & D. Model training & Stratified 5-Fold Cross-Validation
    print("\n" + "=" * 72)
    print("C & D. MODEL COMPARISON & STRATIFIED 5-FOLD CROSS-VALIDATION")
    print("=" * 72)
    cv = StratifiedKFold(n_splits=CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    pipelines = build_candidate_pipelines()

    cv_rows: list[dict[str, Any]] = []
    comparison_rows: list[dict[str, Any]] = []

    for model_name, pipe in pipelines.items():
        fold_scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1_macro", n_jobs=1)
        fold_acc_scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="accuracy", n_jobs=1)
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        y_proba = pipe.predict_proba(X_test)
        test_metrics = evaluate_predictions(y_test, y_pred, y_proba)

        cv_row = {
            "model": model_name,
            "metric": "f1_macro",
            "fold_1": round(float(fold_scores[0]), 4),
            "fold_2": round(float(fold_scores[1]), 4),
            "fold_3": round(float(fold_scores[2]), 4),
            "fold_4": round(float(fold_scores[3]), 4),
            "fold_5": round(float(fold_scores[4]), 4),
            "mean": round(float(fold_scores.mean()), 4),
            "std": round(float(fold_scores.std(ddof=1)), 4),
            "accuracy_cv_mean": round(float(fold_acc_scores.mean()), 4),
            "accuracy_cv_std": round(float(fold_acc_scores.std(ddof=1)), 4),
        }
        cv_rows.append(cv_row)

        comp_row = {
            "model": model_name,
            "cv_f1_macro_mean": cv_row["mean"],
            "cv_f1_macro_std": cv_row["std"],
            "test_accuracy": test_metrics["accuracy"],
            "test_precision_macro": test_metrics["precision_macro"],
            "test_recall_macro": test_metrics["recall_macro"],
            "test_f1_macro": test_metrics["f1_macro"],
            "test_roc_auc_ovr_macro": test_metrics["roc_auc_ovr_macro"],
        }
        comparison_rows.append(comp_row)

        print(
            f"{model_name:24s} | CV F1-macro: {cv_row['mean']:.4f} +/- {cv_row['std']:.4f} "
            f"| Folds: {[round(float(s), 4) for s in fold_scores]} "
            f"| Test Acc: {test_metrics['accuracy']:.4f} | Test F1: {test_metrics['f1_macro']:.4f}"
        )

    # E. Hyperparameter Tuning via GridSearchCV on SVM Pipeline
    print("\n" + "=" * 72)
    print("E. HYPERPARAMETER TUNING (GridSearchCV on SVM Pipeline)")
    print("=" * 72)
    svm_pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("classifier", SVC(probability=True, random_state=RANDOM_STATE)),
        ]
    )

    param_grid = [
        {"classifier__kernel": ["linear"], "classifier__C": [0.1, 1.0, 10.0, 100.0]},
        {
            "classifier__kernel": ["rbf"],
            "classifier__C": [0.1, 1.0, 10.0, 100.0],
            "classifier__gamma": ["scale", "auto", 0.01, 0.1, 1.0],
        },
        {
            "classifier__kernel": ["poly"],
            "classifier__C": [0.1, 1.0, 10.0],
            "classifier__gamma": ["scale", "auto"],
        },
    ]

    grid_search = GridSearchCV(
        estimator=svm_pipeline,
        param_grid=param_grid,
        scoring="f1_macro",
        cv=cv,
        n_jobs=1,
        refit=True,
        return_train_score=True,
    )
    grid_search.fit(X_train, y_train)

    tuning_df = pd.DataFrame(grid_search.cv_results_)
    keep_cols = [
        "rank_test_score",
        "param_classifier__kernel",
        "param_classifier__C",
        "param_classifier__gamma",
        "mean_train_score",
        "mean_test_score",
        "std_test_score",
        "mean_fit_time",
    ]
    tuning_export = (
        tuning_df[keep_cols]
        .sort_values(by=["rank_test_score", "mean_fit_time"])
        .rename(
            columns={
                "param_classifier__kernel": "kernel",
                "param_classifier__C": "C",
                "param_classifier__gamma": "gamma",
                "mean_train_score": "mean_train_f1_macro",
                "mean_test_score": "mean_cv_f1_macro",
                "std_test_score": "std_cv_f1_macro",
            }
        )
    )
    tuning_export["gamma"] = tuning_export["gamma"].fillna("N/A").astype(str)
    tuning_export.to_csv(OUTPUTS_DIR / "hyperparameter_tuning_results.csv", index=False)

    best_params = {k.replace("classifier__", ""): v for k, v in grid_search.best_params_.items()}
    best_cv_score = round(float(grid_search.best_score_), 4)
    best_estimator: Pipeline = grid_search.best_estimator_

    print(f"Total parameter combinations evaluated: {len(tuning_export)}")
    print(f"Best parameters: {best_params}")
    print(f"Best CV F1 macro score: {best_cv_score:.4f}")
    print(f"Best estimator: {best_estimator}")

    # Evaluate Tuned SVM on untouched test set
    best_pred = best_estimator.predict(X_test)
    best_proba = best_estimator.predict_proba(X_test)
    tuned_test_metrics = evaluate_predictions(y_test, best_pred, best_proba)
    tuned_fold_scores = cross_val_score(best_estimator, X_train, y_train, cv=cv, scoring="f1_macro", n_jobs=1)
    tuned_fold_acc = cross_val_score(best_estimator, X_train, y_train, cv=cv, scoring="accuracy", n_jobs=1)

    cv_rows.append(
        {
            "model": "Tuned SVM (GridSearchCV)",
            "metric": "f1_macro",
            "fold_1": round(float(tuned_fold_scores[0]), 4),
            "fold_2": round(float(tuned_fold_scores[1]), 4),
            "fold_3": round(float(tuned_fold_scores[2]), 4),
            "fold_4": round(float(tuned_fold_scores[3]), 4),
            "fold_5": round(float(tuned_fold_scores[4]), 4),
            "mean": round(float(tuned_fold_scores.mean()), 4),
            "std": round(float(tuned_fold_scores.std(ddof=1)), 4),
            "accuracy_cv_mean": round(float(tuned_fold_acc.mean()), 4),
            "accuracy_cv_std": round(float(tuned_fold_acc.std(ddof=1)), 4),
        }
    )
    comparison_rows.append(
        {
            "model": "Tuned SVM (GridSearchCV)",
            "cv_f1_macro_mean": round(float(tuned_fold_scores.mean()), 4),
            "cv_f1_macro_std": round(float(tuned_fold_scores.std(ddof=1)), 4),
            "test_accuracy": tuned_test_metrics["accuracy"],
            "test_precision_macro": tuned_test_metrics["precision_macro"],
            "test_recall_macro": tuned_test_metrics["recall_macro"],
            "test_f1_macro": tuned_test_metrics["f1_macro"],
            "test_roc_auc_ovr_macro": tuned_test_metrics["roc_auc_ovr_macro"],
        }
    )

    cv_df = pd.DataFrame(cv_rows)
    cv_df.to_csv(OUTPUTS_DIR / "cross_validation_results.csv", index=False)

    comparison_df = pd.DataFrame(comparison_rows)
    comparison_df.to_csv(OUTPUTS_DIR / "model_comparison.csv", index=False)

    # F. Final Testing outputs & visualizations
    print("\n" + "=" * 72)
    print("F. FINAL EVALUATION ON UNTOUCHED TEST SET (Tuned SVM)")
    print("=" * 72)
    cm = confusion_matrix(y_test, best_pred)
    clf_report_text = classification_report(y_test, best_pred, target_names=target_names, digits=4)
    clf_report_dict = classification_report(y_test, best_pred, target_names=target_names, output_dict=True)

    print("Confusion Matrix:")
    print(cm)
    print("\nClassification Report:")
    print(clf_report_text)
    print("Final Test Metrics:", json.dumps(tuned_test_metrics, indent=2))

    selected_model_name = "Tuned SVM (GridSearchCV)"
    save_confusion_matrix_plot(cm, target_names, selected_model_name)
    class_aucs = save_roc_curve_plot(y_test, best_proba, target_names, selected_model_name)
    save_model_comparison_plot(comparison_df)

    # Save classification report text file
    report_file_content = (
        f"Classification Report — {selected_model_name}\n"
        f"Generated UTC: {datetime.now(timezone.utc).isoformat()}\n"
        f"Test set size: {len(X_test)} samples (stratified 20% hold-out, random_state={RANDOM_STATE})\n"
        f"Best GridSearchCV params: {json.dumps(best_params)}\n"
        f"Best CV F1 macro: {best_cv_score:.4f}\n"
        + "=" * 68
        + "\n\n"
        + clf_report_text
        + "\nConfusion Matrix (rows=actual, cols=predicted):\n"
        + f"Classes: {target_names}\n"
        + str(cm)
        + "\n\n"
        + f"Multiclass ROC-AUC (OvR Macro): {tuned_test_metrics['roc_auc_ovr_macro']:.4f}\n"
        + f"Per-class ROC-AUC: {json.dumps(class_aucs, indent=2)}\n"
    )
    (OUTPUTS_DIR / "classification_report.txt").write_text(report_file_content, encoding="utf-8")

    # Save worked Z-score example from the REAL fitted StandardScaler
    scaler: StandardScaler = best_estimator.named_steps["scaler"]
    sample_idx = X_test.index[0]
    sample_features = X_test.iloc[0]
    sample_actual = target_names[int(y_test.iloc[0])]
    sample_scaled = scaler.transform(X_test.iloc[[0]])[0]
    sample_pred_idx = int(best_estimator.predict(X_test.iloc[[0]])[0])
    sample_proba = best_estimator.predict_proba(X_test.iloc[[0]])[0]

    worked_example = {
        "test_row_dataset_index": int(sample_idx),
        "actual_species": sample_actual,
        "predicted_species": target_names[sample_pred_idx],
        "predicted_display_name": SPECIES_DISPLAY_MAP[target_names[sample_pred_idx]],
        "raw_measurements": {col: round(float(sample_features[col]), 4) for col in feature_names},
        "scaler_mean": {col: round(float(m), 4) for col, m in zip(feature_names, scaler.mean_)},
        "scaler_scale_std": {col: round(float(s), 4) for col, s in zip(feature_names, scaler.scale_)},
        "standardized_z_scores": {col: round(float(z), 4) for col, z in zip(feature_names, sample_scaled)},
        "class_probabilities": {sp: round(float(p), 4) for sp, p in zip(target_names, sample_proba)},
    }

    # H. Model Serialization
    print("\n" + "=" * 72)
    print("H. MODEL SERIALIZATION (JOBLIB)")
    print("=" * 72)
    joblib.dump(best_estimator, MODEL_PATH)
    model_size_bytes = MODEL_PATH.stat().st_size
    print(f"Saved pipeline to: {MODEL_PATH} ({model_size_bytes:,} bytes)")

    training_date_utc = datetime.now(timezone.utc).isoformat()
    package_versions = {
        "python": platform.python_version(),
        "scikit_learn": sklearn.__version__,
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "seaborn": sns.__version__,
        "joblib": joblib.__version__,
    }

    metadata: dict[str, Any] = {
        "model_name": selected_model_name,
        "model_version": MODEL_VERSION,
        "training_date_utc": training_date_utc,
        "best_parameters": best_params,
        "best_cv_f1_macro": best_cv_score,
        "test_metrics": tuned_test_metrics,
        "random_state": RANDOM_STATE,
        "train_test_split": {"train_samples": int(len(X_train)), "test_samples": int(len(X_test)), "test_size": TEST_SIZE, "stratified": True},
        "feature_names": feature_names,
        "api_feature_keys": [FEATURE_KEY_MAP[f] for f in feature_names],
        "target_names": target_names,
        "target_display_names": [SPECIES_DISPLAY_MAP[t] for t in target_names],
        "model_file": "model/iris_model.joblib",
        "model_size_bytes": int(model_size_bytes),
        "dataset": {
            "name": dataset_info["name"],
            "total_samples": dataset_info["total_samples"],
            "num_features": dataset_info["num_features"],
            "num_classes": dataset_info["num_classes"],
            "samples_per_class": dataset_info["samples_per_class"],
        },
        "validation_bounds_cm": {
            "sepal_length": {"min": 0.1, "max": 20.0},
            "sepal_width": {"min": 0.1, "max": 15.0},
            "petal_length": {"min": 0.1, "max": 20.0},
            "petal_width": {"min": 0.1, "max": 10.0},
        },
        "package_versions": package_versions,
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    # I. Serialization Verification
    print("\n" + "=" * 72)
    print("I. SERIALIZATION CONSISTENCY VERIFICATION")
    print("=" * 72)
    reloaded_model: Pipeline = joblib.load(MODEL_PATH)
    orig_batch_pred = best_estimator.predict(X_test)
    reloaded_batch_pred = reloaded_model.predict(X_test)
    orig_batch_proba = best_estimator.predict_proba(X_test)
    reloaded_batch_proba = reloaded_model.predict_proba(X_test)

    preds_match = bool(np.array_equal(orig_batch_pred, reloaded_batch_pred))
    probas_match = bool(np.allclose(orig_batch_proba, reloaded_batch_proba, atol=1e-12))

    # Single-sample sanity verification
    single_sample = pd.DataFrame(
        [[5.1, 3.5, 1.4, 0.2]],
        columns=feature_names,
    )
    orig_single_pred = int(best_estimator.predict(single_sample)[0])
    reloaded_single_pred = int(reloaded_model.predict(single_sample)[0])
    orig_single_proba = [round(float(p), 6) for p in best_estimator.predict_proba(single_sample)[0]]
    reloaded_single_proba = [round(float(p), 6) for p in reloaded_model.predict_proba(single_sample)[0]]

    verification = {
        "predictions_exact_match_on_test_set": preds_match,
        "probabilities_allclose_on_test_set": probas_match,
        "test_samples_verified": int(len(X_test)),
        "single_sample_input": [5.1, 3.5, 1.4, 0.2],
        "original_single_prediction": target_names[orig_single_pred],
        "reloaded_single_prediction": target_names[reloaded_single_pred],
        "original_single_probabilities": orig_single_proba,
        "reloaded_single_probabilities": reloaded_single_proba,
        "passed": bool(preds_match and probas_match and orig_single_pred == reloaded_single_pred),
    }
    print(f"Batch prediction exact match (n={len(X_test)}): {preds_match}")
    print(f"Batch probability match (atol=1e-12): {probas_match}")
    print(f"Single sample [5.1, 3.5, 1.4, 0.2] -> Original: {target_names[orig_single_pred]} | Reloaded: {target_names[reloaded_single_pred]}")
    print(f"Verification PASSED: {verification['passed']}")

    if not verification["passed"]:
        raise RuntimeError("Joblib serialization verification failed!")

    # Save master evaluation_metrics.json for report/presentation scripts
    evaluation_metrics = {
        "generated_utc": training_date_utc,
        "selected_model": selected_model_name,
        "best_parameters": best_params,
        "best_cv_f1_macro": best_cv_score,
        "tuning_combinations_evaluated": int(len(tuning_export)),
        "final_test_metrics": tuned_test_metrics,
        "roc_auc_per_class": class_aucs,
        "confusion_matrix": cm.tolist(),
        "confusion_matrix_labels": target_names,
        "classification_report_dict": clf_report_dict,
        "model_comparison": comparison_rows,
        "cross_validation": cv_rows,
        "train_test_split": metadata["train_test_split"],
        "dataset_summary": dataset_info,
        "worked_standardization_example": worked_example,
        "serialization_verification": verification,
        "package_versions": package_versions,
        "model_size_bytes": int(model_size_bytes),
    }
    (OUTPUTS_DIR / "evaluation_metrics.json").write_text(
        json.dumps(evaluation_metrics, indent=2), encoding="utf-8"
    )

    # Save human-readable run_summary.txt
    run_summary_lines = [
        "IRIS FLOWER SPECIES PREDICTION SYSTEM — TRAINING RUN SUMMARY",
        "=" * 64,
        f"Training Date (UTC):       {training_date_utc}",
        f"Python Version:            {package_versions['python']}",
        f"Scikit-learn Version:      {package_versions['scikit_learn']}",
        f"Dataset:                   {dataset_info['name']} ({dataset_info['total_samples']} samples, {dataset_info['num_features']} features)",
        f"Train/Test Split:          {len(X_train)} train / {len(X_test)} test (stratified, random_state={RANDOM_STATE})",
        f"Selected Model:            {selected_model_name}",
        f"Best Hyperparameters:      {json.dumps(best_params)}",
        f"GridSearchCV Combinations: {len(tuning_export)}",
        f"Best 5-Fold CV F1 Macro:   {best_cv_score:.4f}",
        f"Test Accuracy:             {tuned_test_metrics['accuracy']:.4f} ({tuned_test_metrics['accuracy']*100:.2f}%)",
        f"Test Precision (Macro):    {tuned_test_metrics['precision_macro']:.4f}",
        f"Test Recall (Macro):       {tuned_test_metrics['recall_macro']:.4f}",
        f"Test F1 Score (Macro):     {tuned_test_metrics['f1_macro']:.4f}",
        f"Test ROC-AUC (OvR Macro):  {tuned_test_metrics['roc_auc_ovr_macro']:.4f}",
        f"Model File:                model/iris_model.joblib ({model_size_bytes:,} bytes)",
        f"Serialization Check:       {'PASS' if verification['passed'] else 'FAIL'}",
        "",
        "Worked Z-Score Standardization Example (First Test Sample):",
        f"  Actual: {worked_example['actual_species']} | Predicted: {worked_example['predicted_species']}",
    ]
    for f in feature_names:
        raw_v = worked_example["raw_measurements"][f]
        mu = worked_example["scaler_mean"][f]
        sd = worked_example["scaler_scale_std"][f]
        zv = worked_example["standardized_z_scores"][f]
        run_summary_lines.append(f"  {f:20s}: ({raw_v:.2f} - {mu:.4f}) / {sd:.4f} = {zv:+.4f}")

    (OUTPUTS_DIR / "run_summary.txt").write_text("\n".join(run_summary_lines) + "\n", encoding="utf-8")

    print("\nAll artifacts generated successfully under model/ and outputs/!")


if __name__ == "__main__":
    main()

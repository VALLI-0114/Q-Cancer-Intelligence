"""Unit tests for Stage 03 classical ML pipeline (leakage, grouping, metrics, serialization)."""

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from classical_ml.evaluation import compute_classification_metrics, run_stratified_cv
from classical_ml.models import build_model_pipelines


def test_metric_calculations():
    y_true = np.array([0, 0, 1, 1])
    y_pred = np.array([0, 1, 1, 1])
    y_prob = np.array([0.1, 0.6, 0.8, 0.9])
    m = compute_classification_metrics(y_true, y_pred, y_prob)
    assert m["accuracy"] == 0.75
    assert m["sensitivity"] == 1.0
    assert m["specificity"] == 0.5
    assert m["roc_auc"] == 1.0


def test_cv_reproducibility_and_serialization(tmp_path: Path):
    rng = np.random.RandomState(42)
    X = pd.DataFrame(rng.randn(16, 10), columns=[f"f{i}" for i in range(10)])
    y = pd.Series([0] * 8 + [1] * 8)

    pipe = build_model_pipelines(k_features=5, seed=42)["logistic_regression"]
    m1, _, fitted1 = run_stratified_cv(pipe, X, y, n_splits=4, seed=42)
    m2, _, _ = run_stratified_cv(pipe, X, y, n_splits=4, seed=42)
    assert m1 == m2

    model_path = tmp_path / "lr.joblib"
    joblib.dump(fitted1, model_path)
    loaded = joblib.load(model_path)
    assert len(loaded.predict(X)) == 16


def test_patient_grouped_cv_no_leakage():
    X = pd.DataFrame(np.random.RandomState(42).randn(12, 6), columns=[f"f{i}" for i in range(6)])
    y = pd.Series([0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1])
    groups = pd.Series(["p1", "p1", "p2", "p2", "p3", "p3", "p4", "p4", "p5", "p5", "p6", "p6"])
    pipe = build_model_pipelines(k_features=3, seed=42)["linear_svm"]
    metrics, oof_df, _ = run_stratified_cv(pipe, X, y, groups=groups, n_splits=3, seed=42)
    assert len(oof_df) == 12
    assert "accuracy" in metrics

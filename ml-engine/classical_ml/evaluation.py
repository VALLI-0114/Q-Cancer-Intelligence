"""Cross-validation, metric computation, and explainability utilities."""

from typing import Any, Dict, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold


def compute_classification_metrics(
    y_true: np.ndarray, y_pred: np.ndarray, y_prob: Optional[np.ndarray] = None
) -> Dict[str, Any]:
    """Compute binary classification metrics from out-of-fold predictions."""
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else 0.0

    metrics: Dict[str, Any] = {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "sensitivity": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "specificity": round(specificity, 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }
    if y_prob is not None and len(np.unique(y_true)) == 2:
        metrics["roc_auc"] = round(float(roc_auc_score(y_true, y_prob)), 4)
    else:
        metrics["roc_auc"] = None
    return metrics


def run_stratified_cv(
    pipeline,
    X: pd.DataFrame,
    y: pd.Series,
    groups: Optional[pd.Series] = None,
    n_splits: int = 5,
    seed: int = 42,
) -> Tuple[Dict[str, Any], pd.DataFrame, Any]:
    """Run leakage-free CV, returning OOF metrics, OOF predictions, and last fitted pipeline."""
    if groups is not None and groups.nunique() >= n_splits and groups.nunique() < len(X):
        cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        splits = list(cv.split(X, y, groups=groups))
    else:
        cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        splits = list(cv.split(X, y))

    oof_pred = np.zeros(len(y), dtype=int)
    oof_prob = np.zeros(len(y), dtype=float)
    last_pipe = None

    for train_idx, test_idx in splits:
        pipe = clone(pipeline)
        k = min(pipe.named_steps["selector"].k, X.shape[1])
        pipe.named_steps["selector"].set_params(k=k)
        pipe.fit(X.iloc[train_idx], y.iloc[train_idx])
        oof_pred[test_idx] = pipe.predict(X.iloc[test_idx])
        if hasattr(pipe, "predict_proba"):
            oof_prob[test_idx] = pipe.predict_proba(X.iloc[test_idx])[:, 1]
        last_pipe = pipe

    metrics = compute_classification_metrics(y.values, oof_pred, oof_prob)
    oof_df = pd.DataFrame(
        {"sample_id": X.index, "y_true": y.values, "y_pred": oof_pred, "y_prob": oof_prob}
    )
    return metrics, oof_df, last_pipe


def extract_explainability(fitted_pipe, X: pd.DataFrame, y: pd.Series, seed: int = 42) -> Dict[str, Any]:
    """Extract top candidate features from fitted pipeline (not validated biomarkers)."""
    selector = fitted_pipe.named_steps["selector"]
    selected_cols = X.columns[selector.get_support()].tolist()
    clf = fitted_pipe.named_steps["clf"]

    top_features: Dict[str, float] = {}
    if hasattr(clf, "coef_"):
        coefs = clf.coef_[0]
        top_features = {col: round(float(val), 4) for col, val in sorted(zip(selected_cols, coefs), key=lambda x: abs(x[1]), reverse=True)[:10]}
    elif hasattr(clf, "feature_importances_"):
        imps = clf.feature_importances_
        top_features = {col: round(float(val), 4) for col, val in sorted(zip(selected_cols, imps), key=lambda x: x[1], reverse=True)[:10]}

    perm = permutation_importance(fitted_pipe, X, y, n_repeats=5, random_state=seed, n_jobs=1)
    perm_top = {
        X.columns[i]: round(float(perm.importances_mean[i]), 4)
        for i in np.argsort(perm.importances_mean)[::-1][:10]
    }
    return {
        "note": "Candidate features from exploratory baseline only; NOT validated cancer biomarkers.",
        "model_top_features": top_features,
        "permutation_top_features": perm_top,
    }

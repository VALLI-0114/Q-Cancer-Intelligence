"""Evaluation utilities for Stage 04 QSVM experiments."""

import time
from typing import Any, Dict, List, Tuple
import numpy as np
import pandas as pd

from classical_ml.evaluation import compute_classification_metrics
from .hybrid_model import run_hybrid_fold


def evaluate_quantum_cv(
    X: pd.DataFrame,
    y: pd.Series,
    folds: List[Dict[str, Any]],
    n_qubits: int,
    reduction_method: str,
    circuit_type: str,
    C: float = 1.0,
    seed: int = 42,
) -> Tuple[Dict[str, Any], pd.DataFrame, List[Dict[str, Any]]]:
    """Run Stage 04 QSVM across exact Stage 03 folds."""
    oof_pred = np.zeros(len(y), dtype=int)
    oof_prob = np.zeros(len(y), dtype=float)
    fold_details: List[Dict[str, Any]] = []
    t0 = time.perf_counter()

    for f in folds:
        tr_ids = f["train_sample_ids"]
        va_ids = f["validation_sample_ids"]
        X_tr = X.loc[tr_ids].values
        y_tr = y.loc[tr_ids].values
        X_va = X.loc[va_ids].values

        y_pred, y_prob, meta = run_hybrid_fold(
            X_tr, y_tr, X_va,
            n_qubits=n_qubits,
            reduction_method=reduction_method,
            circuit_type=circuit_type,
            C=C,
            seed=seed,
        )
        va_pos = [X.index.get_loc(sid) for sid in va_ids]
        oof_pred[va_pos] = y_pred
        oof_prob[va_pos] = y_prob
        fold_details.append({"fold": f["fold"], **meta})

    total_time = round(time.perf_counter() - t0, 4)
    metrics = compute_classification_metrics(y.values, oof_pred, oof_prob)
    metrics["total_runtime_sec"] = total_time
    oof_df = pd.DataFrame({"sample_id": X.index, "y_true": y.values, "y_pred": oof_pred, "y_prob": oof_prob})
    return metrics, oof_df, fold_details

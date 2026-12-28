"""Robustness analysis across noise levels and random seeds."""

from typing import Any, Dict, List
import numpy as np
from .circuit_builder import get_circuit_and_resources
from .noise_models import compute_noisy_kernel
from .qsvm import train_and_predict_qsvm


def evaluate_noise_robustness(
    X_tr_red: np.ndarray,
    y_tr: np.ndarray,
    X_va_red: np.ndarray,
    y_va: np.ndarray,
    n_qubits: int = 4,
) -> List[Dict[str, Any]]:
    """Evaluate QSVM accuracy across increasing depolarizing & readout noise levels."""
    res = get_circuit_and_resources(n_qubits, "entangling_angle")
    levels = [(0.0, 0.0), (0.01, 0.02), (0.05, 0.05), (0.10, 0.10)]
    out = []
    for dep, ro in levels:
        K_tr, K_va, info = compute_noisy_kernel(res["circuit"], X_tr_red, X_va_red, depol_prob=dep, readout_err=ro)
        y_pred, _, _, _ = train_and_predict_qsvm(K_tr, y_tr, K_va, C=1.0, seed=42)
        acc = round(float(np.mean(y_pred == y_va)), 4)
        out.append({"depol_prob": dep, "readout_err": ro, "val_accuracy": acc, "frobenius_deviation": info["frobenius_deviation"]})
    return out

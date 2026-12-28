"""Hybrid quantum-classical workflow (classical reduction -> quantum kernel -> classical SVM)."""

from typing import Any, Dict, Tuple
import numpy as np
from .circuit_builder import get_circuit_and_resources
from .dimensionality_reduction import reduce_fold_features
from .qsvm import train_and_predict_qsvm
from .quantum_kernel import compute_fidelity_kernel


def run_hybrid_fold(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    n_qubits: int,
    reduction_method: str = "pca",
    circuit_type: str = "entangling_angle",
    C: float = 1.0,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Execute one fold of the hybrid quantum-classical pipeline."""
    X_tr_red, X_va_red, red_info = reduce_fold_features(
        X_train, y_train, X_val, n_components=n_qubits, method=reduction_method, seed=seed
    )
    res = get_circuit_and_resources(n_qubits, circuit_type=circuit_type)
    K_tr, K_va, k_val_info = compute_fidelity_kernel(res["circuit"], X_tr_red, X_va_red)
    y_pred, y_prob, _, _ = train_and_predict_qsvm(K_tr, y_train, K_va, C=C, seed=seed)
    meta = {
        "reduction": red_info,
        "circuit": {k: v for k, v in res.items() if k != "circuit"},
        "kernel_validation": k_val_info,
    }
    return y_pred, y_prob, meta

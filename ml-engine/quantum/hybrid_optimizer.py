"""Hybrid Quantum-Classical Optimizer with training-only nested C selection."""

from typing import Any, Dict, Tuple
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.svm import SVC
from .circuit_builder import get_circuit_and_resources
from .dimensionality_reduction import reduce_fold_features
from .quantum_kernel import compute_fidelity_kernel


def run_tuned_hybrid_fold(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    n_qubits: int = 4,
    reduction_method: str = "selectkbest",
    circuit_type: str = "entangling_angle",
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Tune C inside training fold only using inner 3-fold CV, then predict on X_val."""
    X_tr_red, X_va_red, _ = reduce_fold_features(X_train, y_train, X_val, n_components=n_qubits, method=reduction_method, seed=seed)
    res = get_circuit_and_resources(n_qubits, circuit_type=circuit_type)
    K_tr, K_va, _ = compute_fidelity_kernel(res["circuit"], X_tr_red, X_va_red)

    best_c, best_acc = 1.0, -1.0
    if len(y_train) >= 6 and np.min(np.bincount(y_train)) >= 3:
        inner_cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=seed)
        for c_val in (0.1, 1.0, 10.0):
            accs = []
            for itr, iva in inner_cv.split(K_tr, y_train):
                clf = SVC(kernel="precomputed", C=c_val, class_weight="balanced", random_state=seed)
                clf.fit(K_tr[np.ix_(itr, itr)], y_train[itr])
                accs.append(float(np.mean(clf.predict(K_tr[np.ix_(iva, itr)]) == y_train[iva])))
            if np.mean(accs) > best_acc:
                best_acc = float(np.mean(accs))
                best_c = c_val

    final_clf = SVC(kernel="precomputed", C=best_c, class_weight="balanced", probability=True, random_state=seed)
    final_clf.fit(K_tr, y_train)
    return final_clf.predict(K_va), final_clf.predict_proba(K_va)[:, 1], {"selected_C": best_c}

"""Fidelity-based quantum kernel computation and matrix validation."""

import time
from typing import Any, Dict, Tuple
import numpy as np
from qiskit.quantum_info import Statevector


def _compute_statevectors(qc, X: np.ndarray) -> np.ndarray:
    """Simulate statevectors for each sample row in X."""
    params = list(qc.parameters)
    svs = []
    for row in X:
        bound = qc.assign_parameters(dict(zip(params, row)))
        svs.append(Statevector.from_instruction(bound).data)
    return np.asarray(svs)


def compute_fidelity_kernel(
    qc, X_train: np.ndarray, X_val: np.ndarray = None
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Compute K(x, y) = |<phi(x)|phi(y)>|^2 for train-train and val-train."""
    t0 = time.perf_counter()
    sv_tr = _compute_statevectors(qc, X_train)
    K_train = np.abs(sv_tr @ sv_tr.conj().T) ** 2
    K_val = None
    if X_val is not None:
        sv_va = _compute_statevectors(qc, X_val)
        K_val = np.abs(sv_va @ sv_tr.conj().T) ** 2
    elapsed = time.perf_counter() - t0

    eigs = np.linalg.eigvalsh(K_train)
    min_eig = float(np.min(eigs))
    validation = {
        "all_finite": bool(np.isfinite(K_train).all()),
        "symmetric": bool(np.allclose(K_train, K_train.T, atol=1e-8)),
        "diagonal_approx_one": bool(np.allclose(np.diag(K_train), 1.0, atol=1e-6)),
        "min_eigenvalue": round(min_eig, 8),
        "psd_within_tol": bool(min_eig >= -1e-8),
        "kernel_time_sec": round(elapsed, 4),
    }
    return K_train, K_val, validation

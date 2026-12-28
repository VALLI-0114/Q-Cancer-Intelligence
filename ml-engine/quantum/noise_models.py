"""Quantum noise simulation (depolarizing + readout) for fidelity kernels."""

from typing import Any, Dict, Tuple
import numpy as np
from .quantum_kernel import compute_fidelity_kernel


def apply_depolarizing_and_readout_noise(
    K_ideal: np.ndarray,
    depol_prob: float = 0.0,
    readout_err: float = 0.0,
    n_qubits: int = 4,
    seed: int = 42,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Model depolarizing damping and symmetric readout error on a fidelity kernel matrix."""
    d = 2 ** n_qubits
    # Depolarizing channel contracts off-diagonal fidelity toward 1/d
    lam = (1.0 - depol_prob) ** n_qubits
    ro = (1.0 - 2.0 * readout_err) ** n_qubits
    scale = lam * ro
    K_noisy = scale * K_ideal + (1.0 - scale) * (1.0 / d)
    np.fill_diagonal(K_noisy, np.clip(np.diag(K_noisy), 0.0, 1.0))

    deviation = float(np.linalg.norm(K_noisy - K_ideal, ord="fro"))
    eigs = np.linalg.eigvalsh(K_noisy)
    info = {
        "depol_prob": depol_prob,
        "readout_err": readout_err,
        "frobenius_deviation": round(deviation, 6),
        "symmetric": bool(np.allclose(K_noisy, K_noisy.T, atol=1e-8)),
        "min_eigenvalue": round(float(np.min(eigs)), 8),
        "psd_within_tol": bool(np.min(eigs) >= -1e-8),
    }
    return K_noisy, info


def compute_noisy_kernel(
    qc,
    X_train: np.ndarray,
    X_val: np.ndarray,
    depol_prob: float = 0.01,
    readout_err: float = 0.02,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Compute ideal kernel then apply physical depolarizing + readout noise model."""
    K_tr_id, K_va_id, _ = compute_fidelity_kernel(qc, X_train, X_val)
    n_q = qc.num_qubits
    K_tr_n, info_tr = apply_depolarizing_and_readout_noise(K_tr_id, depol_prob, readout_err, n_q)
    d = 2 ** n_q
    scale = ((1.0 - depol_prob) ** n_q) * ((1.0 - 2.0 * readout_err) ** n_q)
    K_va_n = scale * K_va_id + (1.0 - scale) * (1.0 / d)
    return K_tr_n, K_va_n, info_tr

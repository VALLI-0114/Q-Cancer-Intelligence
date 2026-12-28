"""Shallow Variational Quantum-Classical Classifier (VQC) using Statevector + COBYLA."""

import time
from typing import Any, Dict, Tuple
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
from qiskit.quantum_info import Pauli, Statevector
from scipy.optimize import minimize


def _build_vqc_circuit(n_qubits: int) -> Tuple[QuantumCircuit, ParameterVector, ParameterVector]:
    x_params = ParameterVector("x", n_qubits)
    theta_params = ParameterVector("theta", 2 * n_qubits)
    qc = QuantumCircuit(n_qubits)
    for i in range(n_qubits):
        qc.ry(x_params[i], i)
    for i in range(n_qubits):
        qc.ry(theta_params[i], i)
        qc.rz(theta_params[n_qubits + i], i)
    if n_qubits > 1:
        for i in range(n_qubits - 1):
            qc.cx(i, i + 1)
    return qc, x_params, theta_params


def train_and_predict_vqc(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    maxiter: int = 40,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Train a shallow VQC with COBYLA on training fold only."""
    t0 = time.perf_counter()
    n_qubits = X_train.shape[1]
    qc, x_p, th_p = _build_vqc_circuit(n_qubits)
    obs = Pauli("I" * (n_qubits - 1) + "Z")
    rng = np.random.RandomState(seed)
    init_theta = rng.uniform(-0.5, 0.5, size=len(th_p))

    def _predict_probs(X: np.ndarray, theta: np.ndarray) -> np.ndarray:
        probs = []
        th_map = dict(zip(th_p, theta))
        for row in X:
            bind = {**dict(zip(x_p, row)), **th_map}
            sv = Statevector.from_instruction(qc.assign_parameters(bind))
            exp_z = float(np.real(sv.expectation_value(obs)))
            probs.append(0.5 * (1.0 - exp_z))
        return np.clip(np.asarray(probs), 1e-6, 1.0 - 1e-6)

    def _loss(theta: np.ndarray) -> float:
        p = _predict_probs(X_train, theta)
        return float(-np.mean(y_train * np.log(p) + (1 - y_train) * np.log(1 - p)))

    res = minimize(_loss, init_theta, method="COBYLA", options={"maxiter": maxiter})
    val_probs = _predict_probs(X_val, res.x)
    val_preds = (val_probs >= 0.5).astype(int)
    info = {
        "n_qubits": n_qubits,
        "trainable_params": len(th_p),
        "optimizer": "COBYLA",
        "maxiter": maxiter,
        "final_loss": round(float(res.fun), 4),
        "train_time_sec": round(time.perf_counter() - t0, 4),
    }
    return val_preds, val_probs, info

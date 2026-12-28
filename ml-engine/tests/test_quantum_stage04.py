"""Unit & integration tests for Stage 04 QSVM modules."""

import numpy as np
from quantum.circuit_builder import get_circuit_and_resources
from quantum.dimensionality_reduction import reduce_fold_features
from quantum.environment import validate_quantum_environment
from quantum.hybrid_model import run_hybrid_fold
from quantum.quantum_kernel import compute_fidelity_kernel


def test_quantum_environment():
    env = validate_quantum_environment()
    assert env["statevector_simulator_available"] is True
    assert env["real_quantum_hardware_used"] is False


def test_circuit_construction_and_kernel_properties():
    res = get_circuit_and_resources(4, "entangling_angle")
    assert res["n_qubits"] == 4
    assert res["entanglement"] == "linear"

    rng = np.random.RandomState(42)
    X_tr = rng.uniform(0, np.pi, size=(6, 4))
    X_va = rng.uniform(0, np.pi, size=(3, 4))
    K_tr, K_va, val = compute_fidelity_kernel(res["circuit"], X_tr, X_va)
    assert K_tr.shape == (6, 6)
    assert K_va.shape == (3, 6)
    assert val["symmetric"] is True
    assert val["diagonal_approx_one"] is True
    assert val["psd_within_tol"] is True


def test_fold_specific_reduction_and_hybrid_fold():
    rng = np.random.RandomState(42)
    X_tr = rng.randn(10, 20)
    y_tr = np.array([0] * 5 + [1] * 5)
    X_va = rng.randn(4, 20) + 10.0

    X_tr_r, X_va_r, info = reduce_fold_features(X_tr, y_tr, X_va, n_components=4, method="pca", seed=42)
    assert X_tr_r.shape == (10, 4)
    assert X_va_r.shape == (4, 4)
    assert info["method"] == "pca"

    y_pred, y_prob, meta = run_hybrid_fold(X_tr, y_tr, X_va, n_qubits=2, reduction_method="selectkbest", circuit_type="basic_angle", seed=42)
    assert len(y_pred) == 4
    assert len(y_prob) == 4
    assert meta["kernel_validation"]["all_finite"] is True

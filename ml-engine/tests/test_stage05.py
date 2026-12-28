"""Unit & integration tests for Stage 05 modules."""

import numpy as np
from quantum.circuit_builder import get_circuit_and_resources
from quantum.circuit_optimizer import compare_circuit_optimizations
from quantum.hardware_feasibility import generate_hardware_feasibility_report
from quantum.noise_models import compute_noisy_kernel
from quantum.variational_classifier import train_and_predict_vqc


def test_noisy_kernel_behavior():
    res = get_circuit_and_resources(2, "entangling_angle")
    rng = np.random.RandomState(42)
    X_tr = rng.uniform(0, np.pi, size=(6, 2))
    X_va = rng.uniform(0, np.pi, size=(3, 2))
    K_tr, K_va, info = compute_noisy_kernel(res["circuit"], X_tr, X_va, depol_prob=0.05, readout_err=0.05)
    assert K_tr.shape == (6, 6)
    assert K_va.shape == (3, 6)
    assert info["frobenius_deviation"] > 0.0
    assert info["symmetric"] is True


def test_variational_classifier_and_circuit_opt():
    rng = np.random.RandomState(42)
    X_tr = rng.uniform(0, np.pi, size=(8, 2))
    y_tr = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    X_va = rng.uniform(0, np.pi, size=(4, 2))
    preds, probs, info = train_and_predict_vqc(X_tr, y_tr, X_va, maxiter=10, seed=42)
    assert len(preds) == 4 and len(probs) == 4
    assert info["trainable_params"] == 4

    opts = compare_circuit_optimizations(4)
    assert len(opts) == 3
    assert generate_hardware_feasibility_report()["real_hardware_executed"] is False

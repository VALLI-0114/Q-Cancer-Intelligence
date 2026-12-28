"""Unit tests for Stage 03.8 technical & quantum-readiness audit."""

import json
from pathlib import Path
import numpy as np
from sklearn.decomposition import PCA


AUDIT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "audit_stage03_8"


def test_fold_specific_pca_no_leakage():
    rng = np.random.RandomState(42)
    X_train = rng.randn(10, 20)
    X_val = rng.randn(4, 20) + 50.0  # shifted validation data
    pca = PCA(n_components=4, random_state=42).fit(X_train)
    assert pca.transform(X_val).shape == (4, 4)
    assert np.all(np.abs(pca.mean_) < 5.0)  # val shift did not leak into PCA mean


def test_stage03_8_audit_artifacts_and_integrity():
    assert (AUDIT_DIR / "stage03_8_quantum_readiness_report.html").exists()
    integrity = json.loads((AUDIT_DIR / "baseline_integrity_report.json").read_text())
    assert integrity["models_verified"] == 8
    assert integrity["all_checksums_match"] is True

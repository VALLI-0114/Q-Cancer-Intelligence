"""Unit tests for Stage 06.1 unsupervised research & cohort expansion."""

from pathlib import Path
import numpy as np
import pandas as pd
from research.stage06_1.pipeline import _cluster_metrics, _run_unsupervised_suite


def test_unsupervised_suite_reproducible(tmp_path: Path):
    rng = np.random.RandomState(42)
    X = pd.DataFrame(rng.randn(20, 10))
    r1 = _run_unsupervised_suite(X, "TEST_DS", tmp_path, seed=42)
    r2 = _run_unsupervised_suite(X, "TEST_DS", tmp_path, seed=42)
    assert r1["clustering"]["kmeans_k2"] == r2["clustering"]["kmeans_k2"]
    assert (tmp_path / "TEST_DS_pca.png").exists()
    assert (tmp_path / "TEST_DS_pca.pdf").exists()


def test_cluster_metrics_handles_single_cluster():
    X = np.zeros((10, 2))
    labels = np.zeros(10, dtype=int)
    m = _cluster_metrics(X, labels)
    assert m["silhouette"] is None

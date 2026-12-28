"""Unit tests for Stage 03.7 baseline reproducibility package."""

import json
from pathlib import Path
import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines"


def test_reproducibility_package_files_exist():
    for acc in ("GSE214344", "GSE148663"):
        for fname in (
            "sample_inventory.csv",
            "fold_assignments.json",
            "feature_selection.json",
            "preprocessing_config.json",
            "svm_config.json",
            "oof_predictions_validated.csv",
            "validated_metrics.json",
        ):
            assert (BASE_DIR / acc / fname).exists(), f"Missing {acc}/{fname}"

    assert (BASE_DIR / "manifests" / "classical_baseline_manifest.json").exists()
    assert (BASE_DIR / "manifests" / "model_artifact_manifest.json").exists()
    assert (BASE_DIR / "environment" / "hardware_environment.json").exists()


def test_sample_counts_and_fold_disjointness():
    inv214 = pd.read_csv(BASE_DIR / "GSE214344" / "sample_inventory.csv")
    inv148 = pd.read_csv(BASE_DIR / "GSE148663" / "sample_inventory.csv")
    assert len(inv214) == 12
    assert len(inv148) == 32

    folds = json.loads((BASE_DIR / "GSE148663" / "fold_assignments.json").read_text())
    for f in folds["folds"]:
        assert set(f["train_sample_ids"]).isdisjoint(set(f["validation_sample_ids"]))


def test_model_artifacts_loadable():
    man = json.loads((BASE_DIR / "manifests" / "model_artifact_manifest.json").read_text())
    assert len(man["models"]) == 8
    models_dir = BASE_DIR.parent / "models"
    for rec in man["models"]:
        loaded = joblib.load(models_dir / rec["file"])
        assert loaded is not None

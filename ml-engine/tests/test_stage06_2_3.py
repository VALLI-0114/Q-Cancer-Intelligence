"""Unit tests for Stage 06.2.3 GSE149438 QSVM benchmark."""

import json
from pathlib import Path


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_2_3"


def test_stage06_2_3_artifacts_and_scope():
    for fname in (
        "gse149438_qsvm_environment.json",
        "gse149438_qsvm_fold_assignments.json",
        "gse149438_qsvm_experiment_matrix.csv",
        "gse149438_qsvm_classical_comparison.csv",
        "gse149438_qsvm_comparison.json",
        "STAGE_06_2_3_FINAL_REPORT.md",
    ):
        assert (OUT_DIR / fname).exists(), f"Missing {fname}"

    sub = json.loads((OUT_DIR / "gse149438_qsvm_subtype_feasibility.json").read_text())
    assert sub["subtype_qsvm_executed"] is False

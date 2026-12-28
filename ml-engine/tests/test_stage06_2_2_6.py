"""Unit tests for Stage 06.2.2.6 GSE149438 validation & robustness audit."""

import json
from pathlib import Path


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_2_2_6"


def test_stage06_2_2_6_artifacts_and_no_quantum_execution():
    for fname in (
        "gse149438_integrity_audit.json",
        "gse149438_fold_level_metrics.csv",
        "gse149438_confusion_matrices.json",
        "gse149438_imbalance_audit.json",
        "gse149438_leakage_audit.json",
        "gse149438_sample_independence_audit.json",
        "gse149438_feature_stability.csv",
        "gse149438_subtype_feasibility.json",
        "gse149438_robustness_report.json",
        "gse149438_quantum_approval_review.json",
        "STAGE_06_2_2_6_FINAL_REPORT.md",
    ):
        assert (OUT_DIR / fname).exists(), f"Missing {fname}"

    qrev = json.loads((OUT_DIR / "gse149438_quantum_approval_review.json").read_text())
    assert qrev["quantum_executed"] is False
    assert qrev["recommendation"] == "APPROVED_WITH_RESTRICTIONS"

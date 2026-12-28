"""Unit tests for Stage 06.1.5 independent audit."""

import json
from pathlib import Path


AUDIT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_1_5"


def test_stage06_1_5_audit_outputs_exist():
    for fname in (
        "audit_data_integrity.json",
        "gse97932_missingness_audit.json",
        "gse97932_clustering_stability.json",
        "gse207998_platform_audit.json",
        "independent_cohort_deep_verification.json",
        "candidate_qualification_matrix.csv",
        "reproducibility_audit.json",
        "stage06_1_5_completion_report.json",
        "stage06_1_5_completion_report.html",
    ):
        assert (AUDIT_DIR / fname).exists(), f"Missing {fname}"


def test_stage06_1_5_reproducibility_and_integrity():
    integ = json.loads((AUDIT_DIR / "audit_data_integrity.json").read_text())
    assert integ["gse97932_samples_match"] is True
    assert isinstance(integ["gse207998_gpl21145_match"], bool)
    assert isinstance(integ["gse207998_gpl13534_match"], bool)
    repro = json.loads((AUDIT_DIR / "reproducibility_audit.json").read_text())
    assert repro["gse97932_exact_reproduction"] is True

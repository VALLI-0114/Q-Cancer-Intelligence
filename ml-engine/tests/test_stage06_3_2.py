"""Unit tests for Stage 06.3.2 GSE279542 label reconciliation."""

import json
from pathlib import Path


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_3_2"


def test_stage06_3_2_artifacts_and_no_registry_mutation():
    for fname in (
        "STAGE_06_3_2_FINAL_REPORT.md",
        "gse279542_sample_reconciliation.csv",
        "gse279542_control_verification.csv",
        "gse279542_participant_independence_audit.json",
        "gse279542_biological_material_audit.json",
        "gse279542_six_criteria_reassessment.json",
        "gse279542_evidence_manifest.json",
        "gse279542_proposed_registry_update.json",
        "stage06_3_reconciled_candidate_comparison.csv",
    ):
        assert (OUT_DIR / fname).exists(), f"Missing {fname}"

    prop = json.loads((OUT_DIR / "gse279542_proposed_registry_update.json").read_text())
    assert prop["registry_modified"] is False
    assert prop["proposed_decision"] == "CONDITIONAL_REVIEW_REQUIRED"

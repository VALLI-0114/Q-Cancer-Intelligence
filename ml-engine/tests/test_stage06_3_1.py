"""Unit tests for Stage 06.3.1 GSE122126 label reconciliation."""

import json
from pathlib import Path


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_3_1"


def test_stage06_3_1_artifacts_and_no_registry_mutation():
    for fname in (
        "STAGE_06_3_1_FINAL_REPORT.md",
        "gse122126_sample_reconciliation.csv",
        "gse122126_control_verification.csv",
        "gse122126_participant_independence_audit.json",
        "gse122126_biological_material_audit.json",
        "gse122126_six_criteria_reassessment.json",
        "gse122126_evidence_manifest.json",
        "gse122126_proposed_registry_update.json",
    ):
        assert (OUT_DIR / fname).exists(), f"Missing {fname}"

    prop = json.loads((OUT_DIR / "gse122126_proposed_registry_update.json").read_text())
    assert prop["registry_modified"] is False
    assert prop["proposed_decision"] == "CONDITIONAL_REVIEW_REQUIRED"

"""Unit tests for Stage 06.3 discovery & external validation planning."""

import json
from pathlib import Path


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_3"


def test_stage06_3_artifacts_and_no_auto_approval():
    for fname in (
        "stage06_3_candidate_discovery.json",
        "stage06_3_six_criteria_qualification.csv",
        "stage06_3_proposed_registry_updates.json",
        "stage06_3_external_validation_protocol.md",
        "stage06_3_evidence_manifest.json",
        "STAGE_06_3_FINAL_REPORT.md",
    ):
        assert (OUT_DIR / fname).exists(), f"Missing {fname}"

    man = json.loads((OUT_DIR / "stage06_3_evidence_manifest.json").read_text())
    assert man["no_model_training"] is True
    prop = json.loads((OUT_DIR / "stage06_3_proposed_registry_updates.json").read_text())
    assert prop["proposed_updates"] == []

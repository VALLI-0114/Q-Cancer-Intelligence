"""Unit tests for Stage 06.2.5 consolidated synthesis (reporting only)."""

import json
from pathlib import Path
import pandas as pd


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_2_5"


def test_stage06_2_5_artifacts_and_no_new_training():
    for fname in (
        "gse149438_unified_model_comparison.csv",
        "gse149438_classical_summary.json",
        "gse149438_qsvm_summary.json",
        "gse149438_vqc_summary.json",
        "gse149438_hybrid_feasibility_assessment.json",
        "gse149438_artifact_integrity_manifest.json",
        "STAGE_06_2_5_FINAL_REPORT.md",
    ):
        assert (OUT_DIR / fname).exists(), f"Missing {fname}"

    man = json.loads((OUT_DIR / "gse149438_artifact_integrity_manifest.json").read_text())
    assert man["no_new_training"] is True
    df = pd.read_csv(OUT_DIR / "gse149438_unified_model_comparison.csv")
    assert len(df) == 6

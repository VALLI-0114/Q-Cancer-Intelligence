"""Unit tests for Stage 06.1.10 priority cohort investigation."""

import json
from pathlib import Path
import pandas as pd


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_1_10"


def test_stage06_1_10_outputs_and_counts():
    rep = json.loads((OUT_DIR / "stage06_1_10_completion_report.json").read_text())
    assert rep["GSE349373"]["total_gsms"] == 904
    assert rep["GSE337858"]["total_gsms"] == 204
    assert rep["GSE349373"]["qualification"] == "REQUIRES_LABEL_VERIFICATION"
    assert (OUT_DIR / "GSE349373_verified_clinical_labels.csv").exists()
    assert (OUT_DIR / "GSE337858_verified_clinical_labels.csv").exists()

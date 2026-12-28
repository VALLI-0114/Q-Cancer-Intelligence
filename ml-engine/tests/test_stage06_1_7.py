"""Unit tests for Stage 06.1.7 GSE157272 independent investigation."""

import json
from pathlib import Path
import pandas as pd
from research.stage06_1_7.pipeline import classify_gse157272_sample


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_1_7"


def test_classify_gse157272_sample_rules():
    assert classify_gse157272_sample("prostate tissue", "disease state: benign prostate tissue")[0] == "OTHER_CONTROL"
    assert classify_gse157272_sample("prostate tissue", "disease state: metastatic prostate cancer tissue")[0] == "CANCER_TISSUE"
    assert classify_gse157272_sample("blood", "tissue: blood")[0] == "UNKNOWN"


def test_stage06_1_7_outputs_and_48_gsms():
    df = pd.read_csv(OUT_DIR / "GSE157272_verified_clinical_labels.csv")
    assert len(df) == 48
    assert df["gsm_accession"].nunique() == 48
    rep = json.loads((OUT_DIR / "stage06_1_7_completion_report.json").read_text())
    assert rep["tissue_validation_eligibility"] == "NOT_ELIGIBLE"

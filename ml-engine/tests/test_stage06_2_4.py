"""Unit tests for Stage 06.2.4 GSE149438 VQC benchmark."""

import json
from pathlib import Path
import pandas as pd


OUT_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "stage06_2_4"


def test_stage06_2_4_artifacts_and_qubit_limit():
    for fname in (
        "gse149438_vqc_environment.json",
        "gse149438_vqc_experiment_matrix.csv",
        "gse149438_vqc_classical_comparison.csv",
        "gse149438_vqc_seed_robustness.json",
        "gse149438_vqc_statistical_analysis.json",
        "STAGE_06_2_4_FINAL_REPORT.md",
    ):
        assert (OUT_DIR / fname).exists(), f"Missing {fname}"

    res_df = pd.read_csv(OUT_DIR / "gse149438_vqc_resource_usage.csv")
    assert (res_df["n_qubits"] <= 4).all()
    sub = json.loads((OUT_DIR / "gse149438_vqc_subtype_feasibility.json").read_text())
    assert sub["subtype_vqc_executed"] is False

"""Unit tests for Stage 06.0 dataset verification and approval gate."""

from pathlib import Path
from research.dataset_verification.biological_grouping import build_platform_compatibility_matrix
from research.dataset_verification.dataset_approval import evaluate_dataset_approval


def test_biological_compatibility_blocks_cross_origin(tmp_path: Path):
    df = build_platform_compatibility_matrix(str(tmp_path / "compat.csv"))
    row = df[(df["dataset_a"] == "GSE148663") & (df["dataset_b"] == "GSE214344")].iloc[0]
    assert row["compatibility"] == "INCOMPATIBLE"


def test_dataset_approval_gate():
    assert evaluate_dataset_approval("GSE97932", True, False, False)["decision"] == "APPROVED_FOR_UNSUPERVISED_RESEARCH"
    assert evaluate_dataset_approval("GSE207998", True, True, False)["decision"] == "APPROVED_FOR_UNSUPERVISED_RESEARCH"
    assert evaluate_dataset_approval("GSE148663", True, True, True)["decision"] == "APPROVED_WITH_RESTRICTIONS"

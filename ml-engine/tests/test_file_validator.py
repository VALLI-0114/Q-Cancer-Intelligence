"""Tests for file_validator."""

from pathlib import Path
import pandas as pd
from data_acquisition.file_validator import validate_dataset


def test_validate_dataset_binary_ready(tmp_path: Path):
    dl_dir = tmp_path / "downloads"
    dl_dir.mkdir()
    (dl_dir / "matrix.csv").write_text("id,s1,s2\ncg1,0.5,0.8\n", encoding="utf-8")

    meta_csv = tmp_path / "meta.csv"
    pd.DataFrame([
        {"sample_id": "GSM1", "sample_type": "Plasma-derived cfDNA", "verified_label": "Cancer"},
        {"sample_id": "GSM2", "sample_type": "Plasma-derived cfDNA", "verified_label": "Healthy control"},
    ]).to_csv(meta_csv, index=False)

    rep = validate_dataset("GSE00000", dl_dir, meta_csv, [{"num_rows": 1, "file_format": "CSV"}])
    assert rep["validation_status"] == "PASSED"
    assert rep["research_suitability"] == "READY_FOR_BINARY_CLASSIFICATION"

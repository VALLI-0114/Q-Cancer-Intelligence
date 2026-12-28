"""Unit tests for Stage 06.1.6 GPL21145 resolution & candidate GSM verification."""

import json
from pathlib import Path
from unittest.mock import patch
from research.stage06_1_6.pipeline import verify_candidate_cohort


def test_verify_candidate_cohort_mocked(tmp_path: Path):
    mock_gsms = [
        {"gsm_accession": "GSM1", "title": "S1", "source_name": "plasma cfDNA", "characteristics": ["disease: breast cancer"], "platform_id": "GPL21145"},
        {"gsm_accession": "GSM2", "title": "S2", "source_name": "plasma cfDNA", "characteristics": ["disease: healthy control"], "platform_id": "GPL21145"},
    ]
    with patch("research.stage06_1_6.pipeline._fetch_geo_gsm_quick", return_value=mock_gsms):
        res = verify_candidate_cohort("GSE99999", tmp_path)
    assert res["gsm_count"] == 2
    assert res["qualification"] == "VERIFIED_ELIGIBLE"
    assert (tmp_path / "GSE99999_gsm_verification.csv").exists()

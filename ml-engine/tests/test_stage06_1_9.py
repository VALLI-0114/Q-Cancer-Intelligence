"""Unit tests for Stage 06.1.9 batch GSM verification."""

from research.stage06_1_9.pipeline import _map_clinical, _map_material


def test_stage06_1_9_mappings():
    assert _map_material("Plasma-derived cfDNA") == "PLASMA_CFDNA"
    assert _map_material("Serum-derived DNA") == "SERUM_CFDNA"
    assert _map_material("Unknown") == "UNKNOWN"
    assert _map_clinical("Cancer") == "CANCER"
    assert _map_clinical("Healthy control") == "HEALTHY_CONTROL"
    assert _map_clinical("Unverified") == "UNKNOWN"

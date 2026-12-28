"""Unit tests for centralized dataset qualification registry guard."""

import pytest
from data_acquisition.registry_guard import assert_dataset_permitted, check_external_validation_eligibility


def test_registry_guard_permits_approved_and_blocks_excluded():
    assert_dataset_permitted("GSE148663", "EXPLORATORY_SUPERVISED_CLASSIFICATION")
    assert_dataset_permitted("GSE214344", "EXPLORATORY_SUPERVISED_CLASSIFICATION")
    assert_dataset_permitted("GSE97932", "UNSUPERVISED_RESEARCH")
    assert_dataset_permitted("GSE207998", "UNSUPERVISED_RESEARCH")

    for blocked in ("GSE97932", "GSE207998", "GSE157272", "GSE349373", "GSE337858", "GSE122126", "GSE233417"):
        with pytest.raises(PermissionError):
            assert_dataset_permitted(blocked, "EXPLORATORY_SUPERVISED_CLASSIFICATION")


def test_external_validation_6_criteria():
    ok = check_external_validation_eligibility(
        "GSE214344", True, True, True, True, True, True, evidence_reference="GEO:GSE214344"
    )
    assert ok["eligible"] is True
    assert ok["failed_criteria"] == []
    assert ok["timestamp"].endswith("Z")

    # Passing 5 out of 6 criteria must still be rejected
    five_of_six = check_external_validation_eligibility(
        "GSE214344", True, True, True, True, True, False, evidence_reference="GEO:GSE214344"
    )
    assert five_of_six["eligible"] is False
    assert "independent_and_platform_compatible" in five_of_six["failed_criteria"]

    # Unknown / conflicting / unregistered must be rejected
    assert check_external_validation_eligibility(
        "GSE214344", True, "UNKNOWN", True, True, True, True, evidence_reference="GEO:GSE214344"
    )["eligible"] is False
    assert check_external_validation_eligibility(
        "GSE214344", True, True, True, True, True, True, has_conflicting_evidence=True, evidence_reference="GEO:GSE214344"
    )["eligible"] is False
    assert check_external_validation_eligibility(
        "GSE_UNREGISTERED", True, True, True, True, True, True, evidence_reference="GEO:GSE_UNREGISTERED"
    )["eligible"] is False

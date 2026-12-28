"""Unit tests for Stage 06.1.8 plasma cfDNA cohort discovery & qualification."""

from research.stage06_1_8.pipeline import qualify_plasma_candidate


def test_qualify_plasma_candidate_rules():
    assert qualify_plasma_candidate("GSE1", False, True, True, True) == "UNSUITABLE"
    assert qualify_plasma_candidate("GSE2", True, False, True, True) == "REQUIRES_LABEL_VERIFICATION"
    assert qualify_plasma_candidate("GSE3", True, True, False, True) == "DATA_UNAVAILABLE"
    assert qualify_plasma_candidate("GSE4", True, True, True, False) == "PLATFORM_INCOMPATIBLE"
    assert qualify_plasma_candidate("GSE5", True, True, True, True) == "QUALIFIED_FOR_PLASMA_CFDNA_EXTERNAL_VALIDATION"

"""Scientific Approval Gate for Stage 06.0."""

from typing import Any, Dict


def evaluate_dataset_approval(
    accession: str,
    sample_type_verified: bool,
    labels_verified: bool,
    has_controls: bool,
) -> Dict[str, Any]:
    """Assign final scientific approval decision without auto-approving large unverified cohorts."""
    if not sample_type_verified:
        decision = "REQUIRES_MORE_INFORMATION"
    elif labels_verified and has_controls:
        decision = "APPROVED_WITH_RESTRICTIONS"
    elif not labels_verified:
        decision = "APPROVED_FOR_UNSUPERVISED_RESEARCH"
    elif not has_controls:
        decision = "APPROVED_FOR_UNSUPERVISED_RESEARCH"
    else:
        decision = "EXCLUDED"
    return {"accession": accession, "decision": decision}

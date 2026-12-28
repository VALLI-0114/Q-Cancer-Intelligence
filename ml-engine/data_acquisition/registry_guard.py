"""Centralized dataset qualification registry guard."""

import json
import time
from pathlib import Path
from typing import Any, Dict, List

REGISTRY_PATH = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines" / "dataset_qualification_registry.json"


def load_qualification_registry(path: Path = REGISTRY_PATH) -> Dict[str, Any]:
    """Load the centralized Q-Cancer dataset qualification registry."""
    return json.loads(path.read_text(encoding="utf-8"))


def assert_dataset_permitted(accession: str, intended_use: str, path: Path = REGISTRY_PATH) -> None:
    """Raise PermissionError if accession is not permitted for intended_use."""
    reg = load_qualification_registry(path)["datasets"]
    if accession not in reg:
        raise PermissionError(f"Dataset {accession} is not registered in the qualification baseline.")
    entry = reg[accession]
    if intended_use not in entry.get("permitted_uses", []):
        raise PermissionError(
            f"Dataset {accession} ({entry.get('status')}) is NOT permitted for {intended_use}."
        )


def check_external_validation_eligibility(
    accession: str,
    confirmed_plasma_cfdna: Any,
    verified_cancer_diagnoses: Any,
    verified_healthy_controls: Any,
    unique_patient_ids_identified: Any,
    publication_evidence_verified: Any,
    independent_and_platform_compatible: Any,
    has_conflicting_evidence: bool = False,
    evidence_reference: str = "",
    path: Path = REGISTRY_PATH,
) -> Dict[str, Any]:
    """Fail-closed enforcement of all 6 mandatory criteria + central registry check."""
    reg = load_qualification_registry(path)["datasets"]
    criteria = {
        "confirmed_plasma_cfdna": confirmed_plasma_cfdna,
        "verified_cancer_diagnoses": verified_cancer_diagnoses,
        "verified_healthy_controls": verified_healthy_controls,
        "unique_patient_ids_identified": unique_patient_ids_identified,
        "publication_evidence_verified": publication_evidence_verified,
        "independent_and_platform_compatible": independent_and_platform_compatible,
    }
    failed: List[str] = [k for k, v in criteria.items() if v is not True]
    if accession not in reg:
        failed.append("unregistered_in_central_registry")
    if has_conflicting_evidence:
        failed.append("conflicting_evidence_present")
    if not evidence_reference:
        failed.append("missing_evidence_reference")

    eligible = len(failed) == 0
    return {
        "accession": accession,
        "eligible": eligible,
        "failed_criteria": failed,
        "evidence_reference": evidence_reference,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

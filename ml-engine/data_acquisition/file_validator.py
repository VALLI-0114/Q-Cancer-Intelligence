"""Data quality validation and research suitability classification."""

import gzip
import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from .utils import compute_sha256, load_json

logger = logging.getLogger("q_cancer.data_acquisition.file_validator")


def _check_gzip_integrity(path: Path) -> bool:
    """Verify that a .gz file can be opened and read without corruption."""
    try:
        with gzip.open(path, "rb") as f:
            while f.read(1024 * 256):
                pass
        return True
    except Exception:
        return False


def validate_dataset(
    accession: str,
    download_dir: Path,
    metadata_csv: Path,
    inspections: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Run file integrity, metadata, matrix, and research suitability checks."""
    warnings: List[str] = []
    integrity_results: List[Dict[str, Any]] = []
    manifest_path = download_dir / "checksums.json"
    manifest = load_json(manifest_path) if manifest_path.exists() else {}

    data_files = [
        p for p in sorted(download_dir.iterdir())
        if p.is_file() and not p.name.endswith(".part") and p.name != "checksums.json"
    ] if download_dir.exists() else []

    all_files_valid = len(data_files) > 0
    for fpath in data_files:
        size = fpath.stat().st_size
        sha = compute_sha256(fpath)
        gz_ok = _check_gzip_integrity(fpath) if fpath.name.endswith(".gz") else True
        checksum_match = (manifest.get(fpath.name, {}).get("sha256") == sha) if fpath.name in manifest else None

        if size == 0:
            all_files_valid = False
            warnings.append(f"Zero-byte file detected: {fpath.name}")
        if not gz_ok:
            all_files_valid = False
            warnings.append(f"Corrupted gzip archive: {fpath.name}")

        integrity_results.append({
            "file_name": fpath.name,
            "size_bytes": size,
            "sha256": sha,
            "gzip_valid": gz_ok,
            "checksum_matches_manifest": checksum_match,
        })

    # Metadata validation
    meta_checks: Dict[str, Any] = {
        "metadata_exists": metadata_csv.exists(),
        "total_samples": 0,
        "missing_sample_ids": 0,
        "duplicate_sample_ids": 0,
        "unknown_sample_types": 0,
        "unverified_labels": 0,
        "cancer_samples": 0,
        "healthy_control_samples": 0,
        "sample_type_distribution": {},
        "label_distribution": {},
    }

    if metadata_csv.exists():
        df = pd.read_csv(metadata_csv)
        meta_checks["total_samples"] = len(df)
        meta_checks["missing_sample_ids"] = int(df["sample_id"].isna().sum()) if "sample_id" in df else len(df)
        meta_checks["duplicate_sample_ids"] = int(df["sample_id"].duplicated().sum()) if "sample_id" in df else 0
        meta_checks["unknown_sample_types"] = int((df["sample_type"] == "Unknown").sum()) if "sample_type" in df else 0
        meta_checks["unverified_labels"] = int((df["verified_label"] == "Unverified").sum()) if "verified_label" in df else 0
        meta_checks["cancer_samples"] = int((df["verified_label"] == "Cancer").sum()) if "verified_label" in df else 0
        meta_checks["healthy_control_samples"] = int((df["verified_label"] == "Healthy control").sum()) if "verified_label" in df else 0
        meta_checks["sample_type_distribution"] = df["sample_type"].value_counts().to_dict() if "sample_type" in df else {}
        meta_checks["label_distribution"] = df["verified_label"].value_counts().to_dict() if "verified_label" in df else {}

        if len(df["sample_type"].unique()) > 1:
            warnings.append(f"Multiple biological sample types present: {list(df['sample_type'].unique())}")
        if meta_checks["unverified_labels"] > 0:
            warnings.append(f"{meta_checks['unverified_labels']} samples have unverified disease labels")
    else:
        warnings.append("Metadata CSV not found")

    # Research suitability classification
    if not data_files or not all_files_valid:
        suitability = "DOWNLOAD_FAILED" if not data_files else "REQUIRES_MANUAL_REVIEW"
    elif meta_checks["cancer_samples"] > 0 and meta_checks["healthy_control_samples"] > 0:
        has_matrix = any(i.get("num_rows", 0) > 0 for i in inspections)
        suitability = "READY_FOR_BINARY_CLASSIFICATION" if has_matrix else "RAW_DATA_ONLY"
    elif meta_checks["cancer_samples"] > 0 and meta_checks["healthy_control_samples"] == 0:
        suitability = "REQUIRES_CONTROL_COHORT"
    elif meta_checks["unverified_labels"] > 0:
        suitability = "REQUIRES_LABEL_VERIFICATION"
    else:
        suitability = "EXPLORATORY_ONLY"

    return {
        "geo_accession": accession,
        "validation_status": "PASSED" if all_files_valid and meta_checks["metadata_exists"] else "FAILED",
        "research_suitability": suitability,
        "file_integrity": integrity_results,
        "metadata_quality": meta_checks,
        "inspections": inspections,
        "warnings": warnings,
    }

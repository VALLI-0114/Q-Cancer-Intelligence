"""Dataset inventory generator (JSON and CSV) from actual downloaded files and metadata."""

import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from .utils import format_bytes, save_json

logger = logging.getLogger("q_cancer.data_acquisition.dataset_inventory")


def build_inventory_entry(
    accession: str,
    dataset_title: str,
    cancer_category: str,
    official_url: str,
    download_dir: Path,
    validation_report: Dict[str, Any],
    platforms: Dict[str, Any],
    supplementary_files: List[Dict[str, Any]],
    download_status: str,
) -> Dict[str, Any]:
    """Construct a single inventory record from actual disk state and validation output."""
    data_files = [
        p for p in sorted(download_dir.iterdir())
        if p.is_file() and not p.name.endswith(".part") and p.name != "checksums.json"
    ] if download_dir.exists() else []

    total_bytes = sum(p.stat().st_size for p in data_files)
    formats = sorted({i.get("file_format", "OTHER") for i in validation_report.get("inspections", [])})
    meta_q = validation_report.get("metadata_quality", {})

    return {
        "geo_accession": accession,
        "dataset_title": dataset_title,
        "cancer_category": cancer_category,
        "total_geo_samples": meta_q.get("total_samples", 0),
        "downloaded_file_count": len(data_files),
        "total_downloaded_size_bytes": total_bytes,
        "total_downloaded_size_human": format_bytes(total_bytes),
        "available_file_formats": formats,
        "sample_types": meta_q.get("sample_type_distribution", {}),
        "verified_cancer_sample_count": meta_q.get("cancer_samples", 0),
        "verified_healthy_control_count": meta_q.get("healthy_control_samples", 0),
        "unknown_sample_count": meta_q.get("unverified_labels", 0),
        "platforms": list(platforms.keys()),
        "supplementary_file_count": len(supplementary_files),
        "download_status": download_status,
        "validation_status": validation_report.get("validation_status", "UNKNOWN"),
        "research_suitability": validation_report.get("research_suitability", "REQUIRES_MANUAL_REVIEW"),
        "original_source_url": official_url,
    }


def save_inventory(entries: List[Dict[str, Any]], inventory_dir: Path) -> None:
    """Save dataset inventory as both JSON and CSV."""
    inventory_dir.mkdir(parents=True, exist_ok=True)
    json_path = inventory_dir / "dataset_inventory.json"
    csv_path = inventory_dir / "dataset_inventory.csv"

    save_json({"datasets": entries}, json_path)
    df = pd.DataFrame(entries)
    df.to_csv(csv_path, index=False, encoding="utf-8")
    logger.info("Saved dataset inventory to %s and %s", json_path, csv_path)

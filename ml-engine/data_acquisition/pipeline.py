"""Main CLI pipeline for Stage 01 GEO dataset acquisition and validation."""

import argparse
import logging
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import urlparse

from .config import DatasetConfig, PipelineConfig, load_config
from .dataset_inspector import inspect_dataset_directory
from .dataset_inventory import build_inventory_entry, save_inventory
from .downloader import download_file
from .file_validator import validate_dataset
from .geo_client import fetch_geo_series
from .metadata_extractor import extract_metadata
from .report_generator import generate_html_report, save_individual_quality_report
from .supplementary_files import select_files_to_download
from .utils import save_json, setup_logging

logger = logging.getLogger("q_cancer.data_acquisition.pipeline")


def process_dataset(
    ds_cfg: DatasetConfig,
    pipeline_cfg: PipelineConfig,
    metadata_only: bool = False,
    inspect_only: bool = False,
    validate_only: bool = False,
) -> Dict[str, Any]:
    """Run acquisition, metadata extraction, inspection, and validation for one dataset."""
    acc = ds_cfg.accession
    logger.info("=== Processing %s (%s) ===", acc, ds_cfg.cancer_category)

    series_title = ds_cfg.research_description
    platforms: Dict[str, Any] = {}
    supp_classified: List[Dict[str, Any]] = []
    download_status = "SKIPPED"

    if not inspect_only and not validate_only:
        series = fetch_geo_series(acc, ds_cfg.download_dir)
        series_title = series.title
        platforms = series.platforms
        extract_metadata(series, ds_cfg.cancer_category, ds_cfg.metadata_output_path, pipeline_cfg.metadata_dir)

        classified = select_files_to_download(series.supplementary_files)
        supp_classified = [c.__dict__ for c in classified]
        save_json(supp_classified, pipeline_cfg.metadata_dir / f"{acc}_supplementary_files.json")

        if not metadata_only:
            dl_results = []
            for item in classified:
                if item.download_recommended:
                    fname = urlparse(item.url).path.split("/")[-1] or item.filename
                    res = download_file(item.url, ds_cfg.download_dir / fname)
                    dl_results.append(res.status)
            if any(s == "FAILED" for s in dl_results):
                download_status = "PARTIAL_FAILURE" if any(s in ("DOWNLOADED", "SKIPPED_EXISTS") for s in dl_results) else "FAILED"
            elif dl_results:
                download_status = "COMPLETED"
            else:
                download_status = "NO_RECOMMENDED_FILES"

    inspections = inspect_dataset_directory(ds_cfg.download_dir)
    report = validate_dataset(acc, ds_cfg.download_dir, ds_cfg.metadata_output_path, inspections)
    save_individual_quality_report(report, pipeline_cfg.validation_dir)

    inv_entry = build_inventory_entry(
        accession=acc,
        dataset_title=series_title,
        cancer_category=ds_cfg.cancer_category,
        official_url=ds_cfg.official_geo_url,
        download_dir=ds_cfg.download_dir,
        validation_report=report,
        platforms=platforms,
        supplementary_files=supp_classified,
        download_status=download_status,
    )
    return {"report": report, "inventory": inv_entry}


def main() -> None:
    parser = argparse.ArgumentParser(description="Q-Cancer Intelligence Stage 01 GEO Pipeline")
    parser.add_argument("--all", action="store_true", help="Process all configured GEO datasets")
    parser.add_argument("--accession", type=str, help="Process a single GEO accession (e.g. GSE97932)")
    parser.add_argument("--metadata-only", action="store_true", help="Extract metadata without downloading supplementary files")
    parser.add_argument("--inspect-only", action="store_true", help="Inspect already-downloaded files")
    parser.add_argument("--validate-only", action="store_true", help="Validate already-downloaded files and metadata")
    parser.add_argument("--inventory-only", action="store_true", help="Regenerate inventory from existing reports")
    args = parser.parse_args()

    cfg = load_config()
    setup_logging(cfg.logs_dir / "dataset_acquisition.log")
    logger.info("Pipeline started")

    if args.accession:
        if args.accession not in cfg.datasets:
            raise SystemExit(f"Unknown accession: {args.accession}")
        targets = [cfg.datasets[args.accession]]
    else:
        targets = list(cfg.datasets.values())

    reports: List[Dict[str, Any]] = []
    inventories: List[Dict[str, Any]] = []

    for ds_cfg in targets:
        try:
            res = process_dataset(
                ds_cfg,
                cfg,
                metadata_only=args.metadata_only,
                inspect_only=args.inspect_only,
                validate_only=args.validate_only or args.inventory_only,
            )
            reports.append(res["report"])
            inventories.append(res["inventory"])
        except Exception as exc:
            logger.exception("Unhandled error processing %s: %s", ds_cfg.accession, exc)

    if inventories:
        save_inventory(inventories, cfg.inventory_dir)
        generate_html_report(reports, inventories, cfg.validation_dir / "complete_dataset_validation_report.html")

    logger.info("Pipeline finished")


if __name__ == "__main__":
    main()

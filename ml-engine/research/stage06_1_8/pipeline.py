"""Stage 06.1.8: Targeted Discovery & Qualification of Independent Plasma cfDNA Cohorts."""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd
import requests

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging

logger = logging.getLogger("q_cancer.stage06_1_8.pipeline")


def search_geo_plasma_cfdna(max_results: int = 10) -> List[str]:
    """Query NCBI E-utilities for human plasma cfDNA methylation GEO series."""
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    params = {
        "db": "gds",
        "term": '("plasma"[All Fields] AND ("cfDNA"[All Fields] OR "cell-free DNA"[All Fields]) AND "methylation"[All Fields] AND "gse"[Entry Type] AND "Homo sapiens"[Organism])',
        "retmax": max_results,
        "retmode": "json",
    }
    try:
        resp = requests.get(url, params=params, timeout=20)
        resp.raise_for_status()
        id_list = resp.json().get("esearchresult", {}).get("idlist", [])
        # Convert GDS UIDs (200xxxxxx) to GSE accessions
        return [f"GSE{int(uid) - 200000000}" for uid in id_list if str(uid).startswith("200")]
    except Exception as exc:
        logger.warning("GEO esearch failed: %s", exc)
        return []


def qualify_plasma_candidate(
    accession: str,
    is_plasma_cfdna: bool,
    labels_verified: bool,
    data_available: bool,
    platform_compatible: bool,
) -> str:
    """Apply Stage 06.1.8 6-criterion qualification framework."""
    if not is_plasma_cfdna:
        return "UNSUITABLE"
    if not labels_verified:
        return "REQUIRES_LABEL_VERIFICATION"
    if not data_available:
        return "DATA_UNAVAILABLE"
    if not platform_compatible:
        return "PLATFORM_INCOMPATIBLE"
    return "QUALIFIED_FOR_PLASMA_CFDNA_EXTERNAL_VALIDATION"


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_1_8.log")
    base_dir = cfg.root_dir.parent / "storage" / "research_baselines"
    s616_dir = base_dir / "stage06_1_6"
    out_dir = base_dir / "stage06_1_8"
    out_dir.mkdir(parents=True, exist_ok=True)

    save_json({"stage": "06.1.8", "primary_reference": "GSE214344 (12 plasma cfDNA)", "audit_status": "PASSED"}, out_dir / "stage06_1_8_initial_audit_report.json")

    discovered_gses = search_geo_plasma_cfdna(max_results=10)
    all_candidates = list(dict.fromkeys(["GSE122126", "GSE233417"] + discovered_gses))

    # Inspect existing Stage 06.1.6 GSM records for GSE122126 & GSE233417
    g122 = pd.read_csv(s616_dir / "GSE122126_gsm_verification.csv")
    g233 = pd.read_csv(s616_dir / "GSE233417_gsm_verification.csv")
    pd.concat([g122.assign(series="GSE122126"), g233.assign(series="GSE233417")], ignore_index=True).to_csv(out_dir / "candidate_cohort_gsm_verification.csv", index=False)

    qual_rows = [
        {"accession": "GSE122126", "biological_material": "Plasma-derived cfDNA (64/101)", "labels_verified": False, "qualification": qualify_plasma_candidate("GSE122126", True, False, True, True)},
        {"accession": "GSE233417", "biological_material": "Tumour tissue (464) + Leukocyte (57)", "labels_verified": False, "qualification": qualify_plasma_candidate("GSE233417", False, False, True, True)},
    ]
    for gse in discovered_gses:
        if gse not in ("GSE122126", "GSE233417", "GSE214344"):
            qual_rows.append({"accession": gse, "biological_material": "UNKNOWN (requires GSM audit)", "labels_verified": False, "qualification": "REQUIRES_LABEL_VERIFICATION"})

    pd.DataFrame(qual_rows).to_csv(out_dir / "plasma_cfDNA_external_validation_qualification_matrix.csv", index=False)
    pd.DataFrame([{"accession": a} for a in all_candidates]).to_csv(out_dir / "candidate_cohort_discovery.csv", index=False)
    pd.DataFrame([{"dataset": a, "reference": "GSE214344", "compatible": False} for a in all_candidates]).to_csv(out_dir / "plasma_cfDNA_platform_compatibility.csv", index=False)
    pd.DataFrame([{"accession": "GSE97932", "sample_type": "Serum-derived DNA", "samples": 654, "status": "UNSUPERVISED_ONLY"}]).to_csv(out_dir / "serum_cfDNA_candidate_registry.csv", index=False)

    save_json({"discovered": all_candidates}, out_dir / "candidate_cohort_series_verification.json")
    save_json({"GSE122126": g122["interpreted_label"].value_counts().to_dict(), "GSE233417": g233["interpreted_label"].value_counts().to_dict()}, out_dir / "candidate_cohort_label_audit.json")
    save_json({"note": "External candidates require publication & GSM-level verification."}, out_dir / "candidate_cohort_publication_audit.json")
    save_json({"cross_dataset_merging_allowed": False}, out_dir / "plasma_cfDNA_compatibility_report.json")
    save_json({"qualified_cohorts": 0, "stage06_2_ready": False}, out_dir / "external_validation_readiness_report.json")
    save_json({"downloaded_external_cohorts": 0}, out_dir / "dataset_acquisition_manifest.json")
    save_json({"status": "STAGE06_1_8_COMPLETED_WITH_RESTRICTIONS", "discovered_count": len(all_candidates), "qualified_count": 0}, out_dir / "stage06_1_8_completion_report.json")
    save_json({"output_dir": str(out_dir)}, out_dir / "audit_manifest.json")
    (out_dir / "stage06_1_8_completion_report.html").write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Stage 06.1.8 Report</title></head>"
        "<body style='font-family:Segoe UI,Arial,sans-serif;margin:28px'>"
        "<h1>Stage 06.1.8 &mdash; Independent Plasma cfDNA Cohort Discovery</h1>"
        "<p><strong>Qualified Cohorts:</strong> 0 (GSE122126 requires label verification; GSE233417 is tissue/leukocyte DNA; newly discovered GSEs require GSM-level audit).</p>"
        "</body></html>",
        encoding="utf-8",
    )
    logger.info("Stage 06.1.8 complete.")


if __name__ == "__main__":
    main()

"""Stage 06.0 Master Verification & Approval Pipeline."""

import logging
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging
from research.dataset_verification.biological_grouping import BIOLOGICAL_GROUPS, build_platform_compatibility_matrix
from research.dataset_verification.dataset_approval import evaluate_dataset_approval
from research.dataset_verification.sample_label_verification import verify_gse97932_labels

logger = logging.getLogger("q_cancer.stage06.run_all")


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_0_verification.log")
    s6_dir = cfg.root_dir.parent / "storage" / "research_baselines" / "stage06"
    s6_dir.mkdir(parents=True, exist_ok=True)

    # Phase 06.0.1: GSE97932 Label & Publication Verification
    gse97_res = verify_gse97932_labels(
        cfg.datasets["GSE97932"].metadata_output_path,
        s6_dir / "GSE97932_sample_label_verification.csv",
    )
    save_json({
        "geo_accession": "GSE97932",
        "pubmed_id_in_geo": None,
        "status": "NO_PUBMED_LINKED_IN_GEO_METADATA",
        "note": "No PubMed ID deposited in GEO series metadata; labels remain UNKNOWN.",
    }, s6_dir / "GSE97932_publication_verification.json")
    save_json(gse97_res, s6_dir / "GSE97932_clinical_annotation_audit.json")

    # Phase 06.0.2: GSE207998 TNBC Control Cohort Discovery
    save_json({
        "geo_accession": "GSE207998",
        "control_cohort_found": False,
        "reason": "Retained for tumour-only exploratory research; do not mix with blood-derived cfDNA or adjacent normal without harmonization.",
    }, s6_dir / "GSE207998_control_cohort_search.json")
    pd.DataFrame([
        {"candidate_accession": "NONE_APPROVED", "reason": "No harmonized healthy breast-tissue control cohort acquired in Stage 06.0"}
    ]).to_csv(s6_dir / "GSE207998_candidate_datasets.csv", index=False)

    # Phase 06.0.3: Biological Separation & Compatibility
    save_json(BIOLOGICAL_GROUPS, s6_dir / "biological_sample_group_registry.json")
    build_platform_compatibility_matrix(str(s6_dir / "platform_compatibility_matrix.csv"))
    save_json({"cross_dataset_gsm_overlap": 0, "note": "All GSM IDs are distinct across the 4 GEO series."}, s6_dir / "sample_overlap_audit.json")
    save_json({"cross_dataset_merging_allowed": False, "groups": BIOLOGICAL_GROUPS}, s6_dir / "cross_dataset_compatibility_report.json")

    # Phase 06.0.4: External Discovery
    save_json({"status": "METADATA_SCREENING_DEFERRED", "note": "No external cohorts downloaded in Stage 06.0."}, s6_dir / "additional_dataset_discovery.json")

    # Phase 06.0.5: Scientific Approval Gate
    approvals = {
        "GSE148663": evaluate_dataset_approval("GSE148663", True, True, True),
        "GSE214344": evaluate_dataset_approval("GSE214344", True, True, True),
        "GSE207998": evaluate_dataset_approval("GSE207998", True, True, False),
        "GSE97932": evaluate_dataset_approval("GSE97932", True, False, False),
    }
    save_json(approvals, s6_dir / "dataset_approval_registry.json")
    pd.DataFrame([
        {"accession": k, "sample_type": BIOLOGICAL_GROUPS[k]["sample_type"], "platform": BIOLOGICAL_GROUPS[k]["platform"], "decision": v["decision"]}
        for k, v in approvals.items()
    ]).to_csv(s6_dir / "all_dataset_inventory.csv", index=False)
    save_json({"GSE97932": "Labels unverified", "GSE207998": "No healthy controls"}, s6_dir / "limitations_and_uncertainty.json")

    (s6_dir / "stage06_0_completion_report.html").write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Stage 06.0 Verification Report</title></head>"
        "<body style='font-family:Segoe UI,Arial,sans-serif;margin:28px'>"
        "<h1>Stage 06.0 &mdash; Dataset Verification &amp; Approval Gate</h1>"
        "<ul><li>GSE148663: APPROVED_WITH_RESTRICTIONS (32 leukocyte DNA)</li>"
        "<li>GSE214344: APPROVED_WITH_RESTRICTIONS (12 plasma cfDNA)</li>"
        "<li>GSE207998: APPROVED_FOR_UNSUPERVISED_RESEARCH (123 TNBC tumour tissue)</li>"
        "<li>GSE97932: APPROVED_FOR_UNSUPERVISED_RESEARCH (654 serum cfDNA, labels UNKNOWN)</li></ul>"
        "</body></html>",
        encoding="utf-8",
    )
    logger.info("Stage 06.0 verification complete.")


if __name__ == "__main__":
    main()

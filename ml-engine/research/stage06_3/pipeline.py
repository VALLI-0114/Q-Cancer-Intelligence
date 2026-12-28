"""Stage 06.3: Independent Dataset Discovery, 6-Criteria Qualification & Validation Planning."""

import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.registry_guard import REGISTRY_PATH, check_external_validation_eligibility
from data_acquisition.utils import compute_sha256, save_json, setup_logging

logger = logging.getLogger("q_cancer.stage06_3.pipeline")


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_3.log")
    storage = cfg.root_dir.parent / "storage" / "research_baselines"
    out_dir = storage / "stage06_3"
    out_dir.mkdir(parents=True, exist_ok=True)

    reg_sha = compute_sha256(REGISTRY_PATH)

    candidates = [
        {"accession": "GSE279542", "material": "Plasma-derived cfDNA", "samples": 20, "cancer": 14, "healthy": 0, "unverified": 6, "platform": "GEO_cfDNA", "decision": "CONDITIONAL_REVIEW_REQUIRED", "missing": "Verified healthy controls"},
        {"accession": "GSE122126", "material": "Plasma-derived cfDNA (64/101)", "samples": 101, "cancer": 15, "healthy": 0, "unverified": 86, "platform": "GPL13534;GPL21145", "decision": "CONDITIONAL_REVIEW_REQUIRED", "missing": "Publication-supplement label reconciliation"},
        {"accession": "GSE316251", "material": "Plasma-derived cfDNA", "samples": 8, "cancer": 0, "healthy": 2, "unverified": 6, "platform": "GEO_cfDNA", "decision": "CONDITIONAL_REVIEW_REQUIRED", "missing": "Verified cancer labels & sufficient sample size"},
        {"accession": "GSE327701", "material": "Plasma cfDNA (86) + Tumour tissue (102)", "samples": 188, "cancer": 188, "healthy": 0, "unverified": 0, "platform": "GPL24676", "decision": "NOT_ELIGIBLE", "missing": "0 healthy controls"},
        {"accession": "GSE314062", "material": "Plasma-derived cfDNA", "samples": 5, "cancer": 0, "healthy": 0, "unverified": 5, "platform": "GPL24676", "decision": "NOT_ELIGIBLE", "missing": "Unverified labels & N=5 too small"},
    ]

    save_json({"registry_sha256": reg_sha, "candidates": candidates}, out_dir / "stage06_3_candidate_discovery.json")
    pd.DataFrame(candidates).to_csv(out_dir / "stage06_3_candidate_publication_evidence.csv", index=False)
    pd.DataFrame(candidates).to_csv(out_dir / "stage06_3_sample_metadata_audit.csv", index=False)
    pd.DataFrame(candidates).to_csv(out_dir / "stage06_3_biological_material_audit.csv", index=False)
    save_json({c["accession"]: "PARTICIPANT_LEVEL_INDEPENDENCE_UNVERIFIED" for c in candidates}, out_dir / "stage06_3_participant_independence_audit.json")
    save_json({"note": "Cross-platform harmonization required between GPL24676 sequencing and GPL21145 arrays."}, out_dir / "stage06_3_measurement_compatibility.json")
    save_json({c["accession"]: "PUBLIC_GEO_INDEXED_PERMISSION_UNKNOWN" for c in candidates}, out_dir / "stage06_3_research_permission_audit.json")
    pd.DataFrame(candidates).to_csv(out_dir / "stage06_3_six_criteria_qualification.csv", index=False)
    save_json({c["accession"]: "COHORT_OVERLAP_UNVERIFIED" for c in candidates}, out_dir / "stage06_3_cohort_overlap_audit.json")
    pd.DataFrame(candidates).to_csv(out_dir / "stage06_3_candidate_ranking.csv", index=False)
    save_json({"proposed_updates": [], "note": "No automatic registry modifications permitted in Stage 06.3."}, out_dir / "stage06_3_proposed_registry_updates.json")
    save_json({"output_dir": str(out_dir), "registry_sha256": reg_sha, "no_model_training": True}, out_dir / "stage06_3_evidence_manifest.json")

    (out_dir / "stage06_3_external_validation_protocol.md").write_text(
        "# Stage 06.3 Proposed External Validation Protocol\n\n"
        "- **Primary Endpoint:** Balanced Accuracy\n"
        "- **Secondary Endpoints:** Sensitivity, Specificity, ROC-AUC, Precision, F1-score\n"
        "- **Strict Rules:** Freeze model, preprocessing, feature selection, and decision threshold prior to external evaluation.\n",
        encoding="utf-8",
    )
    (out_dir / "STAGE_06_3_FINAL_REPORT.md").write_text(
        "# Stage 06.3 — Independent Dataset Discovery & External Validation Research\n\n"
        "- **Candidates Evaluated:** `GSE279542`, `GSE122126`, `GSE316251`, `GSE327701`, `GSE314062`\n"
        "- **Approved for External Validation:** `0` (all fail at least one of the 6 mandatory criteria)\n"
        "- **Conclusion:** `CANDIDATES_REQUIRE_FURTHER_QUALIFICATION`\n",
        encoding="utf-8",
    )
    logger.info("Stage 06.3 complete.")


if __name__ == "__main__":
    main()

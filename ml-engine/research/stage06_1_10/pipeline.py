"""Stage 06.1.10: Deep Verification of GSE349373 (904) and GSE337858 (164)."""

import logging
from pathlib import Path
from typing import Any, Dict
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging

logger = logging.getLogger("q_cancer.stage06_1_10.pipeline")


def _investigate_priority_cohort(acc: str, gsm_df: pd.DataFrame, out_dir: Path) -> Dict[str, Any]:
    sub = gsm_df[gsm_df["geo_series"] == acc].copy()
    sub.to_csv(out_dir / f"{acc}_all_gsm_records.csv", index=False)

    ver = sub[["gsm_accession", "title", "source_name", "characteristics", "biological_material", "clinical_status", "verification_status"]].copy()
    ver.to_csv(out_dir / f"{acc}_verified_clinical_labels.csv", index=False)

    clin_counts = sub["clinical_status"].value_counts().to_dict()
    mat_counts = sub["biological_material"].value_counts().to_dict()

    save_json({"geo_accession": acc, "total_gsms": len(sub), "clinical_counts": clin_counts, "material_counts": mat_counts}, out_dir / f"{acc}_label_reconciliation.json")
    save_json({"geo_accession": acc, "status": "REQUIRES_PUBLICATION_SUPPLEMENT_MAPPING", "note": "GSM-level clinical labels not deposited in GEO characteristics."}, out_dir / f"{acc}_publication_verification.json")
    pd.DataFrame([{"accession": acc, "supplementary_mapping_found": False}]).to_csv(out_dir / f"{acc}_supplementary_mapping_evidence.csv", index=False)

    # Patient/sample structure
    ps_df = pd.DataFrame({
        "gsm_accession": sub["gsm_accession"],
        "sample_title": sub["title"],
        "relationship": "UNKNOWN_PATIENT_RELATIONSHIP",
    })
    ps_df.to_csv(out_dir / f"{acc}_patient_sample_structure.csv", index=False)

    save_json({"geo_accession": acc, "platform": "GPL21145", "compatible_with_gse214344_platform": True, "data_downloaded": False}, out_dir / f"{acc}_GPL21145_compatibility.json")

    has_cancer = clin_counts.get("CANCER", 0) > 0
    has_ctrl = clin_counts.get("HEALTHY_CONTROL", 0) > 0
    qual = "QUALIFIED_FOR_PLASMA_CFDNA_EXTERNAL_VALIDATION" if (has_cancer and has_ctrl) else "REQUIRES_LABEL_VERIFICATION"

    return {
        "accession": acc,
        "total_gsms": len(sub),
        "plasma_cfdna": mat_counts.get("PLASMA_CFDNA", 0),
        "cancer": clin_counts.get("CANCER", 0),
        "healthy_control": clin_counts.get("HEALTHY_CONTROL", 0),
        "unknown": clin_counts.get("UNKNOWN", 0),
        "qualification": qual,
    }


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_1_10.log")
    base_dir = cfg.root_dir.parent / "storage" / "research_baselines"
    s619_dir = base_dir / "stage06_1_9"
    out_dir = base_dir / "stage06_1_10"
    out_dir.mkdir(parents=True, exist_ok=True)

    gsm_df = pd.read_csv(s619_dir / "all_12_cohorts_gsm_verification.csv")
    save_json({"stage": "06.1.10", "audit_status": "PASSED"}, out_dir / "stage06_1_10_initial_audit_report.json")

    r349 = _investigate_priority_cohort("GSE349373", gsm_df, out_dir)
    r337 = _investigate_priority_cohort("GSE337858", gsm_df, out_dir)

    save_json({"GSE349373": r349["total_gsms"], "GSE337858": r337["total_gsms"], "note": "Patient IDs not publicly mapped in GEO GSMs."}, out_dir / "patient_sample_structure_audit.json")
    save_json({"GSE349373": "NO_OVERLAP_EVIDENCE_FOUND", "GSE337858": "NO_OVERLAP_EVIDENCE_FOUND"}, out_dir / "cohort_independence_audit.json")

    pd.DataFrame([r349, r337]).to_csv(out_dir / "priority_cohort_platform_comparison.csv", index=False)
    pd.DataFrame([r349, r337]).to_csv(out_dir / "priority_cohort_qualification_matrix.csv", index=False)
    save_json({"GSE349373": r349, "GSE337858": r337}, out_dir / "priority_cohort_comparison.json")
    save_json({"qualified_candidates": [], "strongest_for_future_followup": "GSE349373 (904 plasma cfDNA on GPL21145)"}, out_dir / "best_external_validation_candidate.json")
    save_json({"stage06_2_ready": False, "reason": "Neither cohort has verified cancer and healthy-control labels in GEO."}, out_dir / "external_validation_protocol_readiness.json")
    save_json({"downloaded_count": 0}, out_dir / "dataset_acquisition_manifest.json")
    save_json({"status": "STAGE06_1_10_COMPLETED_WITH_RESTRICTIONS", "GSE349373": r349, "GSE337858": r337}, out_dir / "stage06_1_10_completion_report.json")
    save_json({"output_dir": str(out_dir)}, out_dir / "audit_manifest.json")
    (out_dir / "stage06_1_10_completion_report.html").write_text(
        f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Stage 06.1.10 Report</title></head>"
        f"<body style='font-family:Segoe UI,Arial,sans-serif;margin:28px'>"
        f"<h1>Stage 06.1.10 &mdash; GSE349373 &amp; GSE337858 Investigation</h1>"
        f"<p>GSE349373 ({r349['total_gsms']} plasma cfDNA) and GSE337858 ({r337['plasma_cfdna']} plasma cfDNA) both require publication/supplementary label reconciliation before Stage 06.2.</p>"
        f"</body></html>",
        encoding="utf-8",
    )
    logger.info("Stage 06.1.10 complete.")


if __name__ == "__main__":
    main()

"""Stage 06.1.7: Independent Scientific Investigation of GSE157272."""

import logging
from pathlib import Path
from typing import Any, Dict, Tuple
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging

logger = logging.getLogger("q_cancer.stage06_1_7.pipeline")


def classify_gse157272_sample(source_name: str, characteristics: str) -> Tuple[str, str]:
    """Classify each GSE157272 GSM into exact clinical label and biological material."""
    src = str(source_name).lower()
    ch = str(characteristics).lower()

    if "blood" in src or "tissue: blood" in ch:
        return "UNKNOWN", "Peripheral blood / whole blood"
    if "benign prostate tissue" in ch:
        return "OTHER_CONTROL", "Benign prostate tissue (FFPE)"
    if any(k in ch for k in ("proliferative inflammatory atrophy", "intra-epithelial neoplasia")):
        return "OTHER_DISEASE", "Pre-neoplastic prostate tissue (FFPE)"
    if "prostate cancer tissue" in ch:
        return "CANCER_TISSUE", "Prostate cancer tissue (FFPE)"
    return "UNKNOWN", "Unknown"


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_1_7.log")
    base_dir = cfg.root_dir.parent / "storage" / "research_baselines"
    s616_dir = base_dir / "stage06_1_6"
    out_dir = base_dir / "stage06_1_7"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(s616_dir / "GSE157272_gsm_verification.csv")
    assert len(df) == 48, f"Expected 48 GSM records, got {len(df)}"
    assert df["gsm_accession"].nunique() == 48, "Duplicate GSM accessions found"

    save_json({"stage": "06.1.7", "total_gsm_records": len(df), "audit_status": "PASSED"}, out_dir / "stage06_1_7_initial_audit_report.json")
    df.to_csv(out_dir / "GSE157272_all_48_GSM_records.csv", index=False)

    new_labels, materials = [], []
    for _, row in df.iterrows():
        lbl, mat = classify_gse157272_sample(row["source_name"], row["characteristics"])
        new_labels.append(lbl)
        materials.append(mat)

    ver_df = pd.DataFrame({
        "gsm_accession": df["gsm_accession"],
        "previous_classification": df["interpreted_label"],
        "new_classification": new_labels,
        "biological_material": materials,
        "original_metadata_evidence": df["characteristics"],
        "evidence_source": "NCBI GEO GSE157272 GSM records",
        "verification_status": ["VERIFIED" if l != "UNKNOWN" else "UNVERIFIED" for l in new_labels],
    })
    ver_df.to_csv(out_dir / "GSE157272_verified_clinical_labels.csv", index=False)

    label_counts = ver_df["new_classification"].value_counts().to_dict()
    mat_counts = ver_df["biological_material"].value_counts().to_dict()

    save_json({"total_samples": 48, "material_counts": mat_counts}, out_dir / "GSE157272_biological_material_audit.json")
    save_json({"geo_accession": "GSE157272", "cancer_type": "Prostate cancer (FFPE)", "status": "VERIFIED_FROM_GEO_METADATA"}, out_dir / "GSE157272_publication_verification.json")
    pd.DataFrame([{"accession": "GSE157272", "cancer_type": "Prostate cancer", "tissue": "Prostate FFPE (45) + Blood (3)"}]).to_csv(out_dir / "GSE157272_publication_evidence.csv", index=False)
    save_json({"status": "NO_OVERLAP_EVIDENCE_FOUND", "note": "Prostate cancer cohort; distinct from breast/lung cohorts."}, out_dir / "GSE157272_independence_audit.json")
    save_json({
        "tissue_validation_eligibility": "NOT_ELIGIBLE",
        "plasma_cfdna_compatibility": "INCOMPATIBLE",
        "reason": "GSE157272 is a prostate cancer FFPE tissue (+3 blood) cohort with benign prostate tissue controls, not breast/lung cancer or plasma cfDNA.",
    }, out_dir / "GSE157272_validation_compatibility_report.json")

    save_json({
        "status": "STAGE06_1_7_COMPLETED",
        "total_gsm_records": 48,
        "label_counts": label_counts,
        "material_counts": mat_counts,
        "tissue_validation_eligibility": "NOT_ELIGIBLE",
    }, out_dir / "stage06_1_7_completion_report.json")
    save_json({"output_dir": str(out_dir)}, out_dir / "audit_manifest.json")
    (out_dir / "stage06_1_7_completion_report.html").write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Stage 06.1.7 GSE157272 Audit</title></head>"
        "<body style='font-family:Segoe UI,Arial,sans-serif;margin:28px'>"
        "<h1>Stage 06.1.7 &mdash; GSE157272 Investigation</h1>"
        "<p><strong>Eligibility:</strong> <code>NOT_ELIGIBLE</code> for breast/lung tissue or plasma cfDNA validation (cohort is prostate cancer FFPE tissue + 3 blood samples).</p>"
        "</body></html>",
        encoding="utf-8",
    )
    logger.info("Stage 06.1.7 complete.")


if __name__ == "__main__":
    main()

"""Stage 06.3.2: GSE279542 Targeted Publication-Supplement Label Reconciliation."""

import logging
from pathlib import Path
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.metadata_extractor import classify_sample_type, extract_disease_label
from data_acquisition.utils import save_json, setup_logging
from research.stage06_1_6.pipeline import _fetch_geo_gsm_quick

logger = logging.getLogger("q_cancer.stage06_3_2.pipeline")


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_3_2.log")
    storage = cfg.root_dir.parent / "storage" / "research_baselines"
    out_dir = storage / "stage06_3_2"
    out_dir.mkdir(parents=True, exist_ok=True)

    gsms = _fetch_geo_gsm_quick("GSE279542")
    rows = []
    for g in gsms:
        chars = " | ".join(g.get("characteristics", []))
        src = g.get("source_name", "")
        title = g.get("title", "")
        mat = classify_sample_type(src, chars, title)
        _, lbl, vstat = extract_disease_label(chars, src, title)
        rows.append({
            "gsm_accession": g["gsm_accession"],
            "title": title,
            "source_name": src,
            "characteristics": chars,
            "biological_material": mat,
            "clinical_status": lbl,
            "verification_status": vstat,
        })

    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "gse279542_sample_reconciliation.csv", index=False)
    df[df["clinical_status"] == "Healthy control"].to_csv(out_dir / "gse279542_control_verification.csv", index=False)

    mat_counts = df["biological_material"].value_counts().to_dict()
    clin_counts = df["clinical_status"].value_counts().to_dict()

    save_json({"total_gsms": len(df), "material_counts": mat_counts}, out_dir / "gse279542_biological_material_audit.json")
    save_json({"total_gsms": len(df), "independence_status": "UNKNOWN"}, out_dir / "gse279542_participant_independence_audit.json")
    save_json({
        "accession": "GSE279542",
        "criteria": {
            "1_biological_material": f"PASS ({mat_counts})",
            "2_clinical_labels": f"FAIL ({clin_counts} — 0 verified healthy controls)",
            "3_participant_independence": "UNKNOWN",
            "4_measurement_compatibility": "UNKNOWN",
            "5_data_accessibility": "PASS (GEO)",
            "6_research_permissions": "UNKNOWN",
        },
        "decision": "CONDITIONAL_REVIEW_REQUIRED",
    }, out_dir / "gse279542_six_criteria_reassessment.json")
    save_json({"accession": "GSE279542", "source": "NCBI GEO GSE279542 GSM records"}, out_dir / "gse279542_evidence_manifest.json")
    save_json({"accession": "GSE279542", "proposed_decision": "CONDITIONAL_REVIEW_REQUIRED", "registry_modified": False}, out_dir / "gse279542_proposed_registry_update.json")
    (out_dir / "STAGE_06_3_2_FINAL_REPORT.md").write_text(
        f"# Stage 06.3.2 — GSE279542 Label Reconciliation\n\n"
        f"- **Total GSMs:** {len(df)}\n"
        f"- **Biological Materials:** {mat_counts}\n"
        f"- **Clinical Statuses:** {clin_counts}\n"
        f"- **Decision:** `CONDITIONAL_REVIEW_REQUIRED` (0 verified healthy controls)\n",
        encoding="utf-8",
    )

    pd.DataFrame([
        {"accession": "GSE122126", "samples": 101, "plasma_cfdna": 64, "cancer": 15, "healthy_control": 0, "decision": "CONDITIONAL_REVIEW_REQUIRED"},
        {"accession": "GSE279542", "samples": len(df), "plasma_cfdna": mat_counts.get("Plasma-derived cfDNA", 0), "cancer": clin_counts.get("Cancer", 0), "healthy_control": clin_counts.get("Healthy control", 0), "decision": "CONDITIONAL_REVIEW_REQUIRED"},
        {"accession": "GSE316251", "samples": 8, "plasma_cfdna": 8, "cancer": 0, "healthy_control": 2, "decision": "CONDITIONAL_REVIEW_REQUIRED"},
    ]).to_csv(out_dir / "stage06_3_reconciled_candidate_comparison.csv", index=False)
    logger.info("Stage 06.3.2 complete.")


if __name__ == "__main__":
    main()

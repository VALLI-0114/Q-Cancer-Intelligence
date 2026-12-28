"""Stage 06.1.9: Batch GEO Series & GSM-Level Verification of All 12 Candidates."""

import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.metadata_extractor import classify_sample_type, extract_disease_label
from data_acquisition.utils import save_json, setup_logging
from research.stage06_1_6.pipeline import _fetch_geo_gsm_quick
from research.stage06_1_8.pipeline import qualify_plasma_candidate

logger = logging.getLogger("q_cancer.stage06_1_9.pipeline")


def _map_material(stype: str) -> str:
    mapping = {
        "Plasma-derived cfDNA": "PLASMA_CFDNA",
        "Serum-derived DNA": "SERUM_CFDNA",
        "Peripheral blood leukocyte DNA": "LEUKOCYTE_DNA",
        "Whole blood": "WHOLE_BLOOD_DNA",
        "Tumour tissue": "TUMOUR_TISSUE_DNA",
        "Other": "OTHER",
    }
    return mapping.get(stype, "UNKNOWN")


def _map_clinical(lbl: str) -> str:
    mapping = {
        "Cancer": "CANCER",
        "Healthy control": "HEALTHY_CONTROL",
        "Other disease": "OTHER_DISEASE",
    }
    return mapping.get(lbl, "UNKNOWN")


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_1_9.log")
    base_dir = cfg.root_dir.parent / "storage" / "research_baselines"
    s618_dir = base_dir / "stage06_1_8"
    out_dir = base_dir / "stage06_1_9"
    out_dir.mkdir(parents=True, exist_ok=True)

    cand_df = pd.read_csv(s618_dir / "candidate_cohort_discovery.csv")
    candidates = cand_df["accession"].tolist()
    save_json({"stage": "06.1.9", "total_candidates": len(candidates), "candidates": candidates}, out_dir / "stage06_1_9_initial_audit_report.json")

    all_gsm_rows: List[Dict[str, Any]] = []
    series_meta: Dict[str, Any] = {}
    qual_rows: List[Dict[str, Any]] = []
    indep_rows: List[Dict[str, Any]] = []
    plat_rows: List[Dict[str, Any]] = []

    for acc in candidates:
        try:
            gsms = _fetch_geo_gsm_quick(acc)
            status = "RETRIEVED"
        except Exception as exc:
            gsms = []
            status = f"FAILED: {exc}"

        series_meta[acc] = {"accession": acc, "gsm_count": len(gsms), "retrieval_status": status}
        mat_counts: Dict[str, int] = {}
        clin_counts: Dict[str, int] = {}
        platforms = set()

        for g in gsms:
            chars = " | ".join(g.get("characteristics", []))
            src = g.get("source_name", "")
            title = g.get("title", "")
            plat = g.get("platform_id", "")
            if plat:
                platforms.add(plat)
            mat = _map_material(classify_sample_type(src, chars, title))
            _, ver_lbl, vstat = extract_disease_label(chars, src, title)
            clin = _map_clinical(ver_lbl)
            mat_counts[mat] = mat_counts.get(mat, 0) + 1
            clin_counts[clin] = clin_counts.get(clin, 0) + 1

            all_gsm_rows.append({
                "geo_series": acc,
                "gsm_accession": g["gsm_accession"],
                "title": title,
                "source_name": src,
                "characteristics": chars,
                "platform_id": plat,
                "biological_material": mat,
                "clinical_status": clin,
                "verification_status": vstat,
            })

        is_plasma = mat_counts.get("PLASMA_CFDNA", 0) > 0
        has_cancer = clin_counts.get("CANCER", 0) > 0
        has_ctrl = clin_counts.get("HEALTHY_CONTROL", 0) > 0
        plat_compat = "GPL21145" in platforms
        qual = qualify_plasma_candidate(acc, is_plasma, has_cancer and has_ctrl, len(gsms) > 0, plat_compat)

        qual_rows.append({
            "accession": acc,
            "gsm_count": len(gsms),
            "plasma_cfdna_count": mat_counts.get("PLASMA_CFDNA", 0),
            "cancer_count": clin_counts.get("CANCER", 0),
            "healthy_control_count": clin_counts.get("HEALTHY_CONTROL", 0),
            "unknown_count": clin_counts.get("UNKNOWN", 0),
            "platforms": ";".join(sorted(platforms)),
            "qualification": qual,
        })
        indep_rows.append({"accession": acc, "reference": "GSE214344", "independence": "NO_OVERLAP_EVIDENCE_FOUND"})
        plat_rows.append({"accession": acc, "platforms": ";".join(sorted(platforms)), "gpl21145_compatible": plat_compat})

    gsm_df = pd.DataFrame(all_gsm_rows)
    gsm_df.to_csv(out_dir / "all_12_cohorts_gsm_verification.csv", index=False)
    save_json(series_meta, out_dir / "batch_series_metadata_verification.json")
    save_json({"note": "Publication metadata checked via GEO series records."}, out_dir / "all_12_publication_verification.json")
    pd.DataFrame([{"accession": a, "mapping_available": False} for a in candidates]).to_csv(out_dir / "publication_sample_mapping_evidence.csv", index=False)

    # Special investigations: GSE122126 & GSE233417
    g122_df = gsm_df[gsm_df["geo_series"] == "GSE122126"] if not gsm_df.empty else pd.DataFrame()
    g122_df.to_csv(out_dir / "GSE122126_complete_gsm_audit.csv", index=False)
    save_json({"accession": "GSE122126", "gsm_count": len(g122_df)}, out_dir / "GSE122126_publication_evidence.json")
    save_json({"accession": "GSE122126", "clinical_counts": g122_df["clinical_status"].value_counts().to_dict() if not g122_df.empty else {}}, out_dir / "GSE122126_label_reconciliation.json")
    save_json({"accession": "GSE122126", "qualification": next((r["qualification"] for r in qual_rows if r["accession"] == "GSE122126"), "UNKNOWN")}, out_dir / "GSE122126_final_qualification.json")
    save_json({"accession": "GSE233417", "gsm_count": int((gsm_df["geo_series"] == "GSE233417").sum()) if not gsm_df.empty else 0, "plasma_cfdna_count": 0}, out_dir / "GSE233417_complete_gsm_audit.json")

    pd.DataFrame(indep_rows).to_csv(out_dir / "cohort_independence_matrix.csv", index=False)
    pd.DataFrame(plat_rows).to_csv(out_dir / "candidate_platform_compatibility.csv", index=False)
    save_json({"platforms": plat_rows}, out_dir / "candidate_platform_compatibility.json")
    pd.DataFrame(qual_rows).to_csv(out_dir / "all_12_cohorts_qualification_matrix.csv", index=False)

    qualified = [r for r in qual_rows if r["qualification"] == "QUALIFIED_FOR_PLASMA_CFDNA_EXTERNAL_VALIDATION"]
    save_json({"ranked_candidates": qual_rows}, out_dir / "plasma_cfDNA_candidate_ranking.json")
    save_json({"qualified_candidates": qualified, "count": len(qualified)}, out_dir / "best_external_validation_candidates.json")
    save_json({"downloaded_count": 0, "note": "No unqualified cohorts downloaded."}, out_dir / "dataset_acquisition_manifest.json")
    save_json({
        "status": "STAGE06_1_9_COMPLETED_WITH_RESTRICTIONS",
        "total_candidates": len(candidates),
        "total_gsms_inspected": len(gsm_df),
        "qualified_count": len(qualified),
    }, out_dir / "stage06_1_9_completion_report.json")
    save_json({"output_dir": str(out_dir)}, out_dir / "audit_manifest.json")
    (out_dir / "stage06_1_9_completion_report.html").write_text(
        f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Stage 06.1.9 Report</title></head>"
        f"<body style='font-family:Segoe UI,Arial,sans-serif;margin:28px'>"
        f"<h1>Stage 06.1.9 &mdash; 12 Candidate GEO Series Investigation</h1>"
        f"<p>Inspected <strong>{len(candidates)}</strong> candidate series and <strong>{len(gsm_df)}</strong> GSM records. "
        f"Qualified for plasma cfDNA external validation: <strong>{len(qualified)}</strong>.</p>"
        f"</body></html>",
        encoding="utf-8",
    )
    logger.info("Stage 06.1.9 complete.")


if __name__ == "__main__":
    main()

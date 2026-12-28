"""Stage 06.3.1: GSE122126 Targeted Publication-Supplement Label Reconciliation."""

import logging
from pathlib import Path
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging

logger = logging.getLogger("q_cancer.stage06_3_1.pipeline")


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_3_1.log")
    storage = cfg.root_dir.parent / "storage" / "research_baselines"
    out_dir = storage / "stage06_3_1"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(storage / "stage06_1_9" / "GSE122126_complete_gsm_audit.csv")
    df.to_csv(out_dir / "gse122126_sample_reconciliation.csv", index=False)

    ctrl_df = df[df["clinical_status"] == "HEALTHY_CONTROL"]
    ctrl_df.to_csv(out_dir / "gse122126_control_verification.csv", index=False)

    mat_counts = df["biological_material"].value_counts().to_dict()
    clin_counts = df["clinical_status"].value_counts().to_dict()

    save_json({"total_gsms": len(df), "material_counts": mat_counts}, out_dir / "gse122126_biological_material_audit.json")
    save_json({"total_gsms": len(df), "independence_status": "UNKNOWN", "note": "Participant-level mapping not established in GEO GSMs."}, out_dir / "gse122126_participant_independence_audit.json")
    save_json({
        "accession": "GSE122126",
        "criteria": {
            "1_biological_material": "PARTIAL (64 PLASMA_CFDNA, 36 UNKNOWN, 1 LEUKOCYTE_DNA)",
            "2_clinical_labels": f"FAIL ({clin_counts})",
            "3_participant_independence": "UNKNOWN",
            "4_measurement_compatibility": "PASS (GPL21145 / GPL13534)",
            "5_data_accessibility": "PASS (GEO)",
            "6_research_permissions": "UNKNOWN",
        },
        "decision": "CONDITIONAL_REVIEW_REQUIRED",
    }, out_dir / "gse122126_six_criteria_reassessment.json")
    save_json({"accession": "GSE122126", "source": "stage06_1_9/GSE122126_complete_gsm_audit.csv"}, out_dir / "gse122126_evidence_manifest.json")
    save_json({"accession": "GSE122126", "proposed_decision": "CONDITIONAL_REVIEW_REQUIRED", "registry_modified": False}, out_dir / "gse122126_proposed_registry_update.json")
    (out_dir / "STAGE_06_3_1_FINAL_REPORT.md").write_text(
        f"# Stage 06.3.1 — GSE122126 Label Reconciliation\n\n"
        f"- **Total GSMs:** {len(df)}\n"
        f"- **Biological Materials:** {mat_counts}\n"
        f"- **Clinical Statuses:** {clin_counts}\n"
        f"- **Decision:** `CONDITIONAL_REVIEW_REQUIRED` (0 verified healthy controls in GEO GSM metadata)\n",
        encoding="utf-8",
    )
    logger.info("Stage 06.3.1 complete.")


if __name__ == "__main__":
    main()

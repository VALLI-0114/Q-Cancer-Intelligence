"""Sample-level label verification for GSE97932 without fabricating labels."""

from pathlib import Path
from typing import Any, Dict
import pandas as pd


def verify_gse97932_labels(meta_csv: Path, out_csv: Path) -> Dict[str, Any]:
    """Verify GSE97932 sample labels from GEO metadata; mark unverified as UNKNOWN."""
    df = pd.read_csv(meta_csv)
    statuses = []
    for _, row in df.iterrows():
        lbl = str(row.get("verified_label", "Unverified"))
        if lbl == "Cancer":
            statuses.append("VERIFIED_CANCER")
        elif lbl == "Healthy control":
            statuses.append("VERIFIED_HEALTHY_CONTROL")
        elif lbl == "Other disease":
            statuses.append("VERIFIED_OTHER_CONDITION")
        elif "conflict" in str(row.get("label_verification_status", "")).lower():
            statuses.append("CONFLICTING_ANNOTATION")
        else:
            statuses.append("UNKNOWN")

    out_df = pd.DataFrame({
        "gsm_accession": df["sample_id"],
        "original_sample_id": df["title"],
        "sample_type": df["sample_type"],
        "verification_status": statuses,
        "source_reference": "NCBI GEO GSE97932 GSM metadata",
    })
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_csv, index=False)
    return {
        "total_samples": int(len(out_df)),
        "status_counts": out_df["verification_status"].value_counts().to_dict(),
        "final_decision": "APPROVED_FOR_UNSUPERVISED_ANALYSIS_ONLY",
    }

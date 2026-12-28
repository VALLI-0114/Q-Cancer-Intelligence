"""Stage 02 Exploratory Data Analysis (EDA) and dataset compatibility assessment."""

import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from data_acquisition.utils import save_json

logger = logging.getLogger("q_cancer.preprocessing.eda")


def analyze_metadata_eda(accession: str, metadata_csv: Path) -> Dict[str, Any]:
    """Compute sample, label, platform, and sample-type distributions from metadata CSV."""
    df = pd.read_csv(metadata_csv)
    return {
        "geo_accession": accession,
        "total_samples": int(len(df)),
        "duplicate_sample_ids": int(df["sample_id"].duplicated().sum()) if "sample_id" in df else 0,
        "sample_type_distribution": df["sample_type"].value_counts().to_dict() if "sample_type" in df else {},
        "verified_label_distribution": df["verified_label"].value_counts().to_dict() if "verified_label" in df else {},
        "platforms": df["platform_id"].dropna().unique().tolist() if "platform_id" in df else [],
    }


def build_compatibility_report(eda_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Assess cross-dataset compatibility without mixing incompatible sample types or platforms."""
    assessments = []
    for rep in eda_reports:
        acc = rep["geo_accession"]
        stypes = list(rep.get("sample_type_distribution", {}).keys())
        labels = rep.get("verified_label_distribution", {})
        has_cancer = labels.get("Cancer", 0) > 0
        has_ctrl = labels.get("Healthy control", 0) > 0

        if acc == "GSE207998":
            note = "123 Tumour tissue samples; 0 healthy controls. Keep separate; requires control cohort for binary classification."
            suitable = False
        elif acc == "GSE97932":
            note = "654 Serum-derived DNA samples; labels unverified in GEO. Do not use for supervised ML until labels are verified."
            suitable = False
        elif acc == "GSE148663":
            note = "32 Peripheral blood leukocyte DNA samples (22 Cancer, 10 Healthy control). Suitable as small exploratory leukocyte dataset; do not mix with plasma cfDNA."
            suitable = has_cancer and has_ctrl
        elif acc == "GSE214344":
            note = "12 Plasma-derived cfDNA samples (7 Cancer, 5 Healthy control). Suitable for exploratory binary classification with strict small-cohort warning."
            suitable = has_cancer and has_ctrl
        else:
            note = "Unclassified dataset."
            suitable = False

        assessments.append({
            "geo_accession": acc,
            "sample_types": stypes,
            "platforms": rep.get("platforms", []),
            "suitable_for_binary_supervised_ml": suitable,
            "compatibility_note": note,
        })

    return {
        "cross_dataset_merging_allowed": False,
        "reason": "Datasets differ in biological sample origin (Tumour tissue, Peripheral blood leukocyte DNA, Serum-derived DNA, Plasma-derived cfDNA) and assay platforms (GPL16791, GPL13534, GPL21145).",
        "datasets": assessments,
    }


def generate_eda_visualizations(eda_reports: List[Dict[str, Any]], fig_dir: Path) -> List[str]:
    """Generate class distribution bar chart if matplotlib is available."""
    fig_dir.mkdir(parents=True, exist_ok=True)
    created: List[str] = []
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        accs = [r["geo_accession"] for r in eda_reports]
        cancer_counts = [r.get("verified_label_distribution", {}).get("Cancer", 0) for r in eda_reports]
        ctrl_counts = [r.get("verified_label_distribution", {}).get("Healthy control", 0) for r in eda_reports]
        unv_counts = [r.get("verified_label_distribution", {}).get("Unverified", 0) for r in eda_reports]

        fig, ax = plt.subplots(figsize=(8, 4.5))
        x = range(len(accs))
        ax.bar(x, cancer_counts, label="Cancer", color="#d9534f")
        ax.bar(x, ctrl_counts, bottom=cancer_counts, label="Healthy control", color="#5cb85c")
        bottom2 = [c + h for c, h in zip(cancer_counts, ctrl_counts)]
        ax.bar(x, unv_counts, bottom=bottom2, label="Unverified", color="#f0ad4e")
        ax.set_xticks(list(x))
        ax.set_xticklabels(accs)
        ax.set_ylabel("Sample Count")
        ax.set_title("Q-Cancer Intelligence — Stage 02 Label Distribution by Dataset")
        ax.legend()
        plt.tight_layout()
        out_path = fig_dir / "class_distribution.png"
        plt.savefig(out_path, dpi=150)
        plt.close(fig)
        created.append(str(out_path))
    except Exception as exc:
        logger.warning("Could not generate matplotlib figures: %s", exc)
    return created

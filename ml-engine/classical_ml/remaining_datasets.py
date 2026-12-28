"""Stage 03 Investigation & Unsupervised Analysis for GSE207998 and GSE97932."""

import html
import logging
from pathlib import Path
from typing import Any, Dict
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging

logger = logging.getLogger("q_cancer.classical_ml.remaining_datasets")


def _unsupervised_clustering(X: pd.DataFrame, seed: int = 42) -> Dict[str, Any]:
    """Run imputation, scaling, PCA, and KMeans (k=2,3) silhouette evaluation."""
    X_imp = SimpleImputer(strategy="median").fit_transform(X)
    X_scaled = StandardScaler().fit_transform(X_imp)
    n_comp = min(10, X_scaled.shape[0], X_scaled.shape[1])
    X_pca = PCA(n_components=n_comp, random_state=seed).fit_transform(X_scaled)

    sil = {}
    for k in (2, 3):
        if X_pca.shape[0] > k:
            labels = KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(X_pca)
            sil[f"k_{k}_silhouette"] = round(float(silhouette_score(X_pca, labels)), 4)
    return {"samples": int(X.shape[0]), "features": int(X.shape[1]), "pca_components": n_comp, "clustering": sil}


def analyze_gse207998(dl_dir: Path, meta_csv: Path, seed: int = 42) -> Dict[str, Any]:
    """Inspect GSE207998 platforms (GPL21145 & GPL13534) and run platform-separated unsupervised clustering."""
    meta = pd.read_csv(meta_csv)
    epic = pd.read_csv(dl_dir / "GSE207998_arrayProcessedEPIC.txt.gz", sep="\t", nrows=2000, index_col=0)
    k450 = pd.read_csv(dl_dir / "GSE207998_arrayProcessed450k.txt.gz", sep="\t", nrows=2000, index_col=0)

    epic_res = _unsupervised_clustering(epic.apply(pd.to_numeric, errors="coerce").T, seed=seed)
    k450_res = _unsupervised_clustering(k450.apply(pd.to_numeric, errors="coerce").T, seed=seed)

    return {
        "geo_accession": "GSE207998",
        "total_samples": int(len(meta)),
        "platforms": meta["platform_id"].value_counts().to_dict(),
        "subtype_classification_feasible": False,
        "reason": "All 123 samples are TNBC tumour tissue with 0 healthy controls and no sub-subtype labels; kept separate by platform.",
        "unsupervised_analysis": {"GPL21145_EPIC": epic_res, "GPL13534_450K": k450_res},
    }


def analyze_gse97932(dl_dir: Path, meta_csv: Path, seed: int = 42) -> Dict[str, Any]:
    """Verify GSE97932 labels/features and run unsupervised clustering."""
    meta = pd.read_csv(meta_csv)
    df = pd.read_csv(dl_dir / "GSE97932_KangZhang_et.all_2017_processed_LUNC_data.txt.gz", sep="\t", index_col=0)
    missing_rate = round(float(df.isna().sum().sum() / (df.shape[0] * df.shape[1])), 4)
    unsup = _unsupervised_clustering(df, seed=seed)

    label_report = {
        "geo_accession": "GSE97932",
        "total_samples": int(len(meta)),
        "verified_labels": meta["verified_label"].value_counts().to_dict(),
        "supervised_classification_justified": False,
        "reason": "GEO sample characteristics only state 'sample type: cell-free DNA' with no cancer/control labels or PubMed reference.",
    }
    research_report = {
        "geo_accession": "GSE97932",
        "features": int(df.shape[1]),
        "missing_rate": missing_rate,
        "unsupervised_analysis": unsup,
    }
    return {"label_report": label_report, "research_report": research_report}


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage03_remaining_datasets.log")
    reports_dir = cfg.root_dir.parent / "storage" / "reports" / "stage03"
    reports_dir.mkdir(parents=True, exist_ok=True)

    res207 = analyze_gse207998(cfg.datasets["GSE207998"].download_dir, cfg.datasets["GSE207998"].metadata_output_path)
    res97 = analyze_gse97932(cfg.datasets["GSE97932"].download_dir, cfg.datasets["GSE97932"].metadata_output_path)

    save_json(res207, reports_dir / "GSE207998_research_analysis_report.json")
    save_json(res97["label_report"], reports_dir / "GSE97932_label_verification_report.json")
    save_json(res97["research_report"], reports_dir / "GSE97932_research_analysis_report.json")

    html_doc = f"""<!DOCTYPE html>
<html><head><meta charset='utf-8'><title>Remaining Datasets Summary</title></head>
<body style='font-family:Segoe UI,Arial,sans-serif;margin:28px'>
<h1>Stage 03 &mdash; Remaining Datasets (GSE207998 &amp; GSE97932)</h1>
<h2>GSE207998 (123 TNBC Tumour Tissue)</h2>
<p>Supervised classification: <strong>Not justified</strong> (0 healthy controls, no sub-subtype labels). Unsupervised clustering run separately on GPL21145 and GPL13534.</p>
<h2>GSE97932 (654 Serum cfDNA, 888 Features)</h2>
<p>Supervised classification: <strong>Not justified</strong> (labels unverified in GEO). Unsupervised clustering run on 654 &times; 888 matrix.</p>
</body></html>"""
    (reports_dir / "remaining_datasets_experiment_summary.html").write_text(html_doc, encoding="utf-8")
    logger.info("Remaining datasets analysis complete.")


if __name__ == "__main__":
    main()

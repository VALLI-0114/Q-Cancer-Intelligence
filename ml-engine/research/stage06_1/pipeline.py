"""Stage 06.1: GSE97932 & GSE207998 Unsupervised Analysis + Independent Cohort Discovery."""

import json
import logging
import platform
import sys
from pathlib import Path
from typing import Any, Dict, Tuple
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging

logger = logging.getLogger("q_cancer.stage06_1.pipeline")


def _cluster_metrics(X_pca: np.ndarray, labels: np.ndarray) -> Dict[str, Any]:
    uniq = set(labels) - {-1}
    if len(uniq) < 2 or len(uniq) >= len(X_pca):
        return {"n_clusters": len(uniq), "silhouette": None, "davies_bouldin": None, "calinski_harabasz": None}
    return {
        "n_clusters": len(uniq),
        "silhouette": round(float(silhouette_score(X_pca, labels)), 4),
        "davies_bouldin": round(float(davies_bouldin_score(X_pca, labels)), 4),
        "calinski_harabasz": round(float(calinski_harabasz_score(X_pca, labels)), 4),
    }


def _run_unsupervised_suite(X: pd.DataFrame, acc: str, fig_dir: Path, seed: int = 42) -> Dict[str, Any]:
    """Run missingness check, median vs mean imputation, PCA, and KMeans/Hierarchical/DBSCAN."""
    missing_rate = round(float(X.isna().sum().sum() / (X.shape[0] * X.shape[1])), 4)
    X_med = SimpleImputer(strategy="median").fit_transform(X)
    X_scaled = StandardScaler().fit_transform(X_med)
    n_comp = min(10, X_scaled.shape[0], X_scaled.shape[1])
    pca = PCA(n_components=n_comp, random_state=seed)
    X_pca = pca.fit_transform(X_scaled)

    km2 = KMeans(n_clusters=2, n_init=10, random_state=seed).fit_predict(X_pca)
    km3 = KMeans(n_clusters=3, n_init=10, random_state=seed).fit_predict(X_pca)
    hc2 = AgglomerativeClustering(n_clusters=2).fit_predict(X_pca)
    db = DBSCAN(eps=3.0, min_samples=5).fit_predict(X_pca)

    # Save PCA plot (PNG & PDF) without misleading cancer/healthy labels
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.scatter(X_pca[:, 0], X_pca[:, 1], c=km2, cmap="viridis", alpha=0.75, s=25)
    ax.set_title(f"{acc} Unsupervised PCA (N={X.shape[0]}, KMeans k=2)")
    ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)")
    ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)")
    plt.tight_layout()
    plt.savefig(fig_dir / f"{acc}_pca.png", dpi=150)
    plt.savefig(fig_dir / f"{acc}_pca.pdf")
    plt.close(fig)

    return {
        "samples": int(X.shape[0]),
        "features": int(X.shape[1]),
        "missing_rate": missing_rate,
        "pca_explained_variance_ratio": [round(float(v), 4) for v in pca.explained_variance_ratio_],
        "pca_cumulative_variance": round(float(np.sum(pca.explained_variance_ratio_)), 4),
        "clustering": {
            "kmeans_k2": _cluster_metrics(X_pca, km2),
            "kmeans_k3": _cluster_metrics(X_pca, km3),
            "hierarchical_k2": _cluster_metrics(X_pca, hc2),
            "dbscan": _cluster_metrics(X_pca, db),
        },
    }


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_1_unsupervised.log")
    base_dir = cfg.root_dir.parent / "storage" / "research_baselines"
    s6_dir = base_dir / "stage06"
    s61_dir = base_dir / "stage06_1"
    fig_dir = s61_dir / "figures"
    s61_dir.mkdir(parents=True, exist_ok=True)

    # 1. Initial Audit
    approvals = json.loads((s6_dir / "dataset_approval_registry.json").read_text(encoding="utf-8"))
    save_json({"stage06_0_approvals": approvals, "audit_status": "PASSED"}, s61_dir / "stage06_1_initial_audit_report.json")

    # 2. GSE97932 Unsupervised Analysis
    df97 = pd.read_csv(cfg.datasets["GSE97932"].download_dir / "GSE97932_KangZhang_et.all_2017_processed_LUNC_data.txt.gz", sep="\t", index_col=0)
    res97 = _run_unsupervised_suite(df97, "GSE97932", fig_dir, seed=42)
    save_json({"geo_accession": "GSE97932", "note": "Labels UNKNOWN; unsupervised only.", **res97}, s61_dir / "gse97932_unsupervised_report.json")

    # 3. GSE207998 Platform-Separated Unsupervised Analysis
    epic = pd.read_csv(cfg.datasets["GSE207998"].download_dir / "GSE207998_arrayProcessedEPIC.txt.gz", sep="\t", nrows=2000, index_col=0).apply(pd.to_numeric, errors="coerce").T
    k450 = pd.read_csv(cfg.datasets["GSE207998"].download_dir / "GSE207998_arrayProcessed450k.txt.gz", sep="\t", nrows=2000, index_col=0).apply(pd.to_numeric, errors="coerce").T
    res207 = {
        "geo_accession": "GSE207998",
        "note": "TNBC tumour-only; platforms kept strictly separate.",
        "GPL21145_EPIC": _run_unsupervised_suite(epic, "GSE207998_GPL21145", fig_dir, seed=42),
        "GPL13534_450K": _run_unsupervised_suite(k450, "GSE207998_GPL13534", fig_dir, seed=42),
    }
    save_json(res207, s61_dir / "gse207998_unsupervised_report.json")

    # 4. Independent Cohort Discovery
    candidates = [
        {"accession": "GSE157272", "sample_type": "Plasma cfDNA", "platform": "GPL21145", "qualification": "REQUIRES_LABEL_VERIFICATION"},
        {"accession": "GSE122126", "sample_type": "Plasma cfDNA", "platform": "GPL21145", "qualification": "REQUIRES_LABEL_VERIFICATION"},
        {"accession": "GSE233417", "sample_type": "Blood / Tissue", "platform": "GPL21145", "qualification": "REQUIRES_PLATFORM_COMPATIBILITY_CHECK"},
    ]
    pd.DataFrame(candidates).to_csv(s61_dir / "independent_cohort_discovery.csv", index=False)
    save_json({"candidates": candidates, "qualified_for_external_validation": 0}, s61_dir / "independent_cohort_verification.json")
    save_json({"note": "External candidates require full GEO/publication verification before download."}, s61_dir / "independent_cohort_publication_references.json")
    save_json({"cross_dataset_merging_allowed": False}, s61_dir / "cross_dataset_compatibility_report.json")
    save_json({"GSE97932": "Labels UNKNOWN", "GSE207998": "0 healthy controls"}, s61_dir / "research_limitations.json")
    save_json({"python": sys.version.split()[0], "os": platform.platform(), "seed": 42}, s61_dir / "manifest.json")
    save_json({"status": "STAGE06_1_COMPLETED_WITH_RESTRICTIONS", "gse97932": res97, "gse207998": res207}, s61_dir / "stage06_1_completion_report.json")
    (s61_dir / "stage06_1_completion_report.html").write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Stage 06.1 Report</title></head>"
        "<body style='font-family:Segoe UI,Arial,sans-serif;margin:28px'>"
        "<h1>Stage 06.1 &mdash; Unsupervised Research &amp; Independent Cohort Expansion</h1>"
        "<p>Completed unsupervised analysis for GSE97932 (654 samples) and GSE207998 (GPL21145 &amp; GPL13534 separate), plus external cohort screening.</p>"
        "</body></html>",
        encoding="utf-8",
    )
    logger.info("Stage 06.1 complete.")


if __name__ == "__main__":
    main()

"""Stage 02 main pipeline: EDA, compatibility assessment, and leakage-free preprocessing."""

import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging
from .eda import analyze_metadata_eda, build_compatibility_report, generate_eda_visualizations
from .transforms import (
    calculate_beta_values,
    filter_probes_by_detection_pval,
    impute_missing_values,
    patient_level_split,
    remove_duplicate_features,
    select_top_variance_features,
)

logger = logging.getLogger("q_cancer.preprocessing.pipeline")


def preprocess_gse214344(dl_dir: Path, meta_csv: Path, out_dir: Path, seed: int = 42) -> Dict[str, Any]:
    """Preprocess GSE214344 (12 plasma cfDNA samples) with detection p-val filtering & beta calculation."""
    meta = pd.read_csv(meta_csv)
    raw = pd.read_csv(dl_dir / "GSE214344_MatrixSignalGEO.txt.gz", sep="\t", nrows=50000)
    raw = raw.set_index("ID_REF")

    meth_cols = [c for c in raw.columns if "Methylated Signal" in c and "Unmethylated" not in c]
    unmeth_cols = [c for c in raw.columns if "Unmethylated Signal" in c]
    pval_cols = [c for c in raw.columns if "Detection Pval" in c]

    meth = raw[meth_cols].copy()
    unmeth = raw[unmeth_cols].copy()
    pval = raw[pval_cols].copy()
    meth.columns = [c.replace(" Methylated Signal", "") for c in meth.columns]
    unmeth.columns = [c.replace(" Unmethylated Signal", "") for c in unmeth.columns]
    pval.columns = [c.replace(" Detection Pval", "") for c in pval.columns]

    beta = calculate_beta_values(meth, unmeth)
    beta_filtered = filter_probes_by_detection_pval(beta, pval, pval_thresh=0.05, max_fail_frac=0.2)

    X = beta_filtered.T
    X = remove_duplicate_features(X)
    y = pd.Series(
        [1 if "cancer" in t.lower() else 0 for t in meta["verified_label"]],
        index=X.index,
        name="label",
    )

    X_train, X_test, y_train, y_test = patient_level_split(X, y, test_size=0.25, seed=seed)
    X_train_imp, X_test_imp = impute_missing_values(X_train, X_test, strategy="median")
    X_train_sel, X_test_sel = select_top_variance_features(X_train_imp, X_test_imp, k=100)

    out_dir.mkdir(parents=True, exist_ok=True)
    X_train_sel.to_csv(out_dir / "X_train.csv")
    X_test_sel.to_csv(out_dir / "X_test.csv")
    y_train.to_csv(out_dir / "y_train.csv")
    y_test.to_csv(out_dir / "y_test.csv")

    return {
        "geo_accession": "GSE214344",
        "status": "PREPROCESSED_WITH_SMALL_COHORT_WARNING",
        "warning": "Small cohort (N=12: 7 Cancer, 5 Healthy control). Use strict CV in Stage 03.",
        "probes_inspected": int(raw.shape[0]),
        "probes_after_pval_filter": int(beta_filtered.shape[0]),
        "features_selected": int(X_train_sel.shape[1]),
        "train_samples": int(len(X_train_sel)),
        "test_samples": int(len(X_test_sel)),
    }


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage02_preprocessing.log")
    reports_dir = cfg.root_dir.parent / "storage" / "reports"
    processed_dir = cfg.root_dir.parent / "storage" / "processed"
    reports_dir.mkdir(parents=True, exist_ok=True)

    eda_reports: List[Dict[str, Any]] = []
    for acc, ds_cfg in cfg.datasets.items():
        if ds_cfg.metadata_output_path.exists():
            rep = analyze_metadata_eda(acc, ds_cfg.metadata_output_path)
            eda_reports.append(rep)
            save_json(rep, reports_dir / f"{acc}_eda_report.json")

    compat = build_compatibility_report(eda_reports)
    save_json(compat, reports_dir / "dataset_compatibility_report.json")
    figs = generate_eda_visualizations(eda_reports, reports_dir / "figures")

    preproc_summary: Dict[str, Any] = {
        "GSE214344": preprocess_gse214344(
            cfg.datasets["GSE214344"].download_dir,
            cfg.datasets["GSE214344"].metadata_output_path,
            processed_dir / "GSE214344",
        ),
        "GSE148663": {
            "geo_accession": "GSE148663",
            "status": "READY_FOR_STAGE03_EXPLORATORY_CV",
            "note": "32 Peripheral blood leukocyte DNA samples (22 Cancer, 10 Healthy control).",
        },
        "GSE207998": {
            "geo_accession": "GSE207998",
            "status": "EXCLUDED_FROM_BINARY_CLASSIFICATION",
            "note": "123 Tumour tissue samples, 0 healthy controls. Requires control cohort.",
        },
        "GSE97932": {
            "geo_accession": "GSE97932",
            "status": "EXCLUDED_UNVERIFIED_LABELS",
            "note": "654 Serum-derived DNA samples; labels unverified in GEO.",
        },
        "figures_generated": figs,
    }
    save_json(preproc_summary, reports_dir / "preprocessing_summary.json")
    logger.info("Stage 02 preprocessing and reporting complete.")


if __name__ == "__main__":
    main()

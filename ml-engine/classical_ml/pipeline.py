"""Stage 03 Classical ML Baseline Pipeline for GSE214344 and GSE148663."""

import gzip
import logging
from pathlib import Path
from typing import Any, Dict, Tuple
import joblib
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging
from preprocessing.transforms import calculate_beta_values, filter_probes_by_detection_pval, remove_duplicate_features
from .evaluation import extract_explainability, run_stratified_cv
from .models import build_model_pipelines

logger = logging.getLogger("q_cancer.classical_ml.pipeline")


def _load_gse214344(dl_dir: Path, meta_csv: Path) -> Tuple[pd.DataFrame, pd.Series]:
    meta = pd.read_csv(meta_csv)
    raw = pd.read_csv(dl_dir / "GSE214344_MatrixSignalGEO.txt.gz", sep="\t", nrows=50000).set_index("ID_REF")
    meth = raw[[c for c in raw.columns if "Methylated Signal" in c and "Unmethylated" not in c]].copy()
    unmeth = raw[[c for c in raw.columns if "Unmethylated Signal" in c]].copy()
    pval = raw[[c for c in raw.columns if "Detection Pval" in c]].copy()
    meth.columns = [c.replace(" Methylated Signal", "") for c in meth.columns]
    unmeth.columns = [c.replace(" Unmethylated Signal", "") for c in unmeth.columns]
    pval.columns = [c.replace(" Detection Pval", "") for c in pval.columns]

    beta = calculate_beta_values(meth, unmeth)
    beta_filt = filter_probes_by_detection_pval(beta, pval, pval_thresh=0.05, max_fail_frac=0.2)
    X = remove_duplicate_features(beta_filt.T)
    y = pd.Series([1 if "cancer" in t.lower() else 0 for t in meta["verified_label"]], index=X.index, name="label")
    return X, y


def _load_gse148663(dl_dir: Path, meta_csv: Path) -> Tuple[pd.DataFrame, pd.Series]:
    meta = pd.read_csv(meta_csv).set_index("sample_id")
    mat_path = dl_dir / "GSE148663_series_matrix.txt.gz"
    with gzip.open(mat_path, "rt", encoding="utf-8", errors="replace") as f:
        skip = 0
        for i, line in enumerate(f):
            if line.startswith("!series_matrix_table_begin"):
                skip = i + 1
                break
    df = pd.read_csv(mat_path, sep="\t", skiprows=skip, nrows=5000, comment="!", index_col=0)
    df = df.apply(pd.to_numeric, errors="coerce")
    X = remove_duplicate_features(df.T)
    y = pd.Series([1 if "cancer" in str(meta.loc[s, "verified_label"]).lower() else 0 for s in X.index], index=X.index, name="label")
    return X, y


def _run_dataset_experiment(
    accession: str, X: pd.DataFrame, y: pd.Series, reports_dir: Path, models_dir: Path, seed: int = 42
) -> Dict[str, Any]:
    pipelines = build_model_pipelines(k_features=50, seed=seed)
    results: Dict[str, Any] = {}
    comp_rows = []
    oof_all = []
    explain_all: Dict[str, Any] = {}

    for name, pipe in pipelines.items():
        metrics, oof_df, last_pipe = run_stratified_cv(pipe, X, y, n_splits=5, seed=seed)
        results[name] = metrics
        comp_rows.append({"model": name, **{k: v for k, v in metrics.items() if k != "confusion_matrix"}})
        oof_df["model"] = name
        oof_all.append(oof_df)
        joblib.dump(last_pipe, models_dir / f"{accession}_{name}.joblib")
        if name in ("logistic_regression", "random_forest"):
            explain_all[name] = extract_explainability(last_pipe, X, y, seed=seed)

    pd.DataFrame(comp_rows).to_csv(reports_dir / f"{accession}_model_comparison.csv", index=False)
    pd.concat(oof_all, ignore_index=True).to_csv(reports_dir / f"{accession}_oof_predictions.csv", index=False)
    save_json(results, reports_dir / f"{accession}_results.json")
    save_json(explain_all, reports_dir / f"{accession}_explainability.json")
    return results


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage03_classical_ml.log")
    reports_dir = cfg.root_dir.parent / "storage" / "reports" / "stage03"
    models_dir = cfg.root_dir.parent / "storage" / "models"
    reports_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)

    X214, y214 = _load_gse214344(cfg.datasets["GSE214344"].download_dir, cfg.datasets["GSE214344"].metadata_output_path)
    res214 = _run_dataset_experiment("GSE214344", X214, y214, reports_dir, models_dir, seed=42)

    X148, y148 = _load_gse148663(cfg.datasets["GSE148663"].download_dir, cfg.datasets["GSE148663"].metadata_output_path)
    res148 = _run_dataset_experiment("GSE148663", X148, y148, reports_dir, models_dir, seed=42)

    save_json(
        {
            "GSE214344": "Very small cohort (N=12: 7 Cancer, 5 Healthy control); exploratory only, high variance.",
            "GSE148663": "Small exploratory cohort (N=32: 22 Cancer, 10 Healthy control); leukocyte DNA, not plasma cfDNA.",
            "excluded": ["GSE207998 (no healthy controls)", "GSE97932 (unverified labels)"],
        },
        reports_dir / "limitations_and_uncertainty.json",
    )
    save_json({"seed": 42, "cv": "5-fold StratifiedKFold", "datasets": ["GSE214344", "GSE148663"]}, reports_dir / "reproducibility_manifest.json")
    logger.info("Stage 03 classical ML experiments complete.")


if __name__ == "__main__":
    main()

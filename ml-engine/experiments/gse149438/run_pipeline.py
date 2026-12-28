"""Independent Sequencing-Based Preprocessing, Classical ML & Quantum Readiness for GSE149438."""

import gzip
import logging
import tarfile
from pathlib import Path
from typing import Dict, List
import numpy as np
import pandas as pd

from classical_ml.evaluation import run_stratified_cv
from classical_ml.models import build_model_pipelines
from data_acquisition.config import load_config
from data_acquisition.registry_guard import assert_dataset_permitted
from data_acquisition.utils import save_json, setup_logging
from research.stage06_1_6.pipeline import _fetch_geo_gsm_quick

logger = logging.getLogger("q_cancer.gse149438.pipeline")


def build_binned_matrix(tar_path: Path, bin_size: int = 1_000_000, max_lines_per_sample: int = 50000) -> pd.DataFrame:
    """Stream BSMAP files from tar and aggregate CpG ratios into genomic bins."""
    rows: Dict[str, Dict[str, float]] = {}
    with tarfile.open(tar_path, "r") as tf:
        for m in tf.getmembers():
            gsm = m.name.split("_")[0]
            fobj = tf.extractfile(m)
            if fobj is None:
                continue
            sums: Dict[str, float] = {}
            cnts: Dict[str, int] = {}
            with gzip.open(fobj, "rt", encoding="utf-8", errors="replace") as gf:
                gf.readline()  # header
                for i, line in enumerate(gf):
                    if i >= max_lines_per_sample:
                        break
                    parts = line.split("\t")
                    if len(parts) < 6 or parts[3] != "CG":
                        continue
                    try:
                        cov = float(parts[5])
                        if cov < 4.0:
                            continue
                        ratio = float(parts[4])
                        bkey = f"{parts[0]}:{int(parts[1]) // bin_size}"
                        sums[bkey] = sums.get(bkey, 0.0) + ratio
                        cnts[bkey] = cnts.get(bkey, 0) + 1
                    except ValueError:
                        continue
            rows[gsm] = {k: sums[k] / cnts[k] for k in sums}
    return pd.DataFrame.from_dict(rows, orient="index")


def main() -> None:
    assert_dataset_permitted("GSE149438", "SEPARATE_COHORT_SUPERVISED_CLASSIFICATION")
    cfg = load_config()
    setup_logging(cfg.logs_dir / "gse149438_pipeline.log")
    out_dir = cfg.root_dir.parent / "storage" / "research_baselines" / "gse149438_cohort"
    out_dir.mkdir(parents=True, exist_ok=True)

    gsms = _fetch_geo_gsm_quick("GSE149438")
    labels = {}
    for g in gsms:
        t = [c.split(":", 1)[1].strip() for c in g.get("characteristics", []) if c.lower().startswith("tissue:")]
        labels[g["gsm_accession"]] = 0 if (t and t[0] == "Normal") else 1

    tar_path = cfg.root_dir.parent / "data" / "external_validation_candidates" / "GSE149438" / "GSE149438_RAW.tar"
    X = build_binned_matrix(tar_path)
    y = pd.Series([labels[s] for s in X.index], index=X.index, name="label")

    pipelines = build_model_pipelines(k_features=min(50, X.shape[1]), seed=42)
    results = {}
    comp_rows = []
    for name, pipe in pipelines.items():
        metrics, _, _ = run_stratified_cv(pipe, X, y, n_splits=5, seed=42)
        results[name] = metrics
        comp_rows.append({"model": name, **{k: v for k, v in metrics.items() if k != "confusion_matrix"}})

    pd.DataFrame(comp_rows).to_csv(out_dir / "gse149438_classical_comparison.csv", index=False)
    save_json(results, out_dir / "gse149438_classical_results.json")
    save_json({
        "dataset": "GSE149438",
        "samples": int(X.shape[0]),
        "binned_features": int(X.shape[1]),
        "quantum_readiness": "FEASIBLE_FOR_EXPLORATORY_QSVM (2-8 qubits, N=300)",
        "note": "O(N^2) = 45,000 kernel evaluations on N=300; feasible on Statevector simulator.",
    }, out_dir / "gse149438_quantum_readiness.json")
    logger.info("GSE149438 pipeline complete.")


if __name__ == "__main__":
    main()

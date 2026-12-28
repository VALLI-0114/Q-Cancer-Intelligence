"""Main Stage 04 QSVM benchmark pipeline."""

import argparse
import json
import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from classical_ml.pipeline import _load_gse148663, _load_gse214344
from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging
from .config import QuantumExperimentConfig
from .environment import validate_quantum_environment
from .evaluation import evaluate_quantum_cv

logger = logging.getLogger("q_cancer.quantum.pipeline")


def run_dataset_qsvm(acc: str, q_cfg: QuantumExperimentConfig) -> Dict[str, Any]:
    cfg = load_config()
    storage = cfg.root_dir.parent / "storage"
    base_dir = storage / "research_baselines"
    out_dir = base_dir / "stage04"
    out_dir.mkdir(parents=True, exist_ok=True)

    folds_data = json.loads((base_dir / acc / "fold_assignments.json").read_text(encoding="utf-8"))
    folds = folds_data["folds"]

    if acc == "GSE214344":
        X, y = _load_gse214344(cfg.datasets[acc].download_dir, cfg.datasets[acc].metadata_output_path)
        meta_ids = pd.read_csv(cfg.datasets[acc].metadata_output_path)["sample_id"].values
        X.index = meta_ids
        y.index = meta_ids
    elif acc == "GSE148663":
        X, y = _load_gse148663(cfg.datasets[acc].download_dir, cfg.datasets[acc].metadata_output_path)
    else:
        raise ValueError(f"Dataset {acc} not approved for Stage 04.")

    results: Dict[str, Any] = {}
    oof_list: List[pd.DataFrame] = []
    comp_rows: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []

    min_train_n = min(len(f["train_sample_ids"]) for f in folds)

    for n_q in q_cfg.qubit_counts:
        for red in q_cfg.reduction_methods:
            if red == "pca" and n_q > min_train_n:
                skipped.append({"dataset": acc, "qubits": n_q, "reduction": red, "reason": f"n_qubits={n_q} > min_train_n={min_train_n}"})
                continue
            for ctype in q_cfg.circuit_types:
                exp_id = f"{ctype}_{red}_{n_q}q"
                metrics, oof_df, fold_details = evaluate_quantum_cv(
                    X, y, folds, n_qubits=n_q, reduction_method=red, circuit_type=ctype, C=q_cfg.svm_c, seed=q_cfg.seed
                )
                results[exp_id] = {"metrics": metrics, "fold_details": fold_details}
                oof_df["dataset"] = acc
                oof_df["experiment"] = exp_id
                oof_list.append(oof_df)
                comp_rows.append({"dataset": acc, "model": exp_id, **{k: v for k, v in metrics.items() if k != "confusion_matrix"}})

    save_json({"dataset": acc, "results": results, "skipped": skipped}, out_dir / f"{acc}_quantum_results.json")
    return {"results": results, "oof": oof_list, "comp": comp_rows, "skipped": skipped}


def main(datasets: List[str] = None) -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage04_qsvm.log")
    q_cfg = QuantumExperimentConfig()
    out_dir = cfg.root_dir.parent / "storage" / "research_baselines" / "stage04"
    out_dir.mkdir(parents=True, exist_ok=True)

    env_rep = validate_quantum_environment()
    save_json(env_rep, out_dir / "environment_report.json")
    save_json(q_cfg.__dict__, out_dir / "quantum_configuration.json")

    targets = datasets or ["GSE148663", "GSE214344"]
    all_comp, all_oof, all_skipped = [], [], []
    for acc in targets:
        res = run_dataset_qsvm(acc, q_cfg)
        all_comp.extend(res["comp"])
        all_oof.extend(res["oof"])
        all_skipped.extend(res["skipped"])

    # Combine with Stage 03 classical baseline comparison
    classical_comp = pd.read_csv(cfg.root_dir.parent / "storage" / "research_baselines" / "classical_baseline_comparison.csv")
    quantum_comp = pd.DataFrame(all_comp)
    pd.concat([classical_comp, quantum_comp], ignore_index=True).to_csv(out_dir / "quantum_classical_comparison.csv", index=False)
    if all_oof:
        pd.concat(all_oof, ignore_index=True).to_csv(out_dir / "oof_predictions.csv", index=False)

    save_json({"skipped_experiments": all_skipped}, out_dir / "experiment_manifest.json")
    save_json({"GSE214344": "Small cohort (N=12); exploratory only.", "simulator": "Noiseless Statevector; not real quantum hardware."}, out_dir / "limitations_and_uncertainty.json")
    (out_dir / "stage04_completion_report.html").write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Stage 04 QSVM Report</title></head>"
        "<body><h1>Q-Cancer Intelligence &mdash; Stage 04 Exploratory QSVM Benchmark</h1>"
        "<p>Completed Statevector fidelity-kernel QSVM benchmarks on GSE148663 and GSE214344 using Stage 03 folds.</p>"
        "</body></html>",
        encoding="utf-8",
    )
    logger.info("Stage 04 QSVM benchmark complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, default=None)
    args = parser.parse_args()
    main([args.dataset] if args.dataset else None)

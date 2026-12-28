"""Stage 05 Master Experiment Runner."""

import json
import logging
from typing import Any, Dict, List
import numpy as np
import pandas as pd

from classical_ml.evaluation import compute_classification_metrics
from classical_ml.pipeline import _load_gse148663, _load_gse214344
from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging
from quantum.circuit_optimizer import compare_circuit_optimizations
from quantum.dimensionality_reduction import reduce_fold_features
from quantum.hardware_feasibility import generate_hardware_feasibility_report
from quantum.hybrid_optimizer import run_tuned_hybrid_fold
from quantum.robustness import evaluate_noise_robustness
from quantum.variational_classifier import train_and_predict_vqc
from .run_integrity_audit import run_integrity_audit

logger = logging.getLogger("q_cancer.stage05.run_all")


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage05_experiments.log")
    base_dir = cfg.root_dir.parent / "storage" / "research_baselines"
    s5_dir = base_dir / "stage05"
    s5_dir.mkdir(parents=True, exist_ok=True)

    run_integrity_audit()

    hybrid_results: Dict[str, Any] = {}
    noise_results: Dict[str, Any] = {}
    comp_rows: List[Dict[str, Any]] = []
    oof_rows: List[pd.DataFrame] = []

    for acc in ("GSE148663", "GSE214344"):
        folds = json.loads((base_dir / acc / "fold_assignments.json").read_text(encoding="utf-8"))["folds"]
        if acc == "GSE214344":
            X, y = _load_gse214344(cfg.datasets[acc].download_dir, cfg.datasets[acc].metadata_output_path)
            mids = pd.read_csv(cfg.datasets[acc].metadata_output_path)["sample_id"].values
            X.index, y.index = mids, mids
        else:
            X, y = _load_gse148663(cfg.datasets[acc].download_dir, cfg.datasets[acc].metadata_output_path)

        # Tuned Hybrid Kernel + VQC (4 qubits, SelectKBest)
        oof_h_pred, oof_h_prob = np.zeros(len(y), dtype=int), np.zeros(len(y), dtype=float)
        oof_v_pred, oof_v_prob = np.zeros(len(y), dtype=int), np.zeros(len(y), dtype=float)
        fold0_noise = None

        for f in folds:
            tr_ids, va_ids = f["train_sample_ids"], f["validation_sample_ids"]
            X_tr, y_tr = X.loc[tr_ids].values, y.loc[tr_ids].values
            X_va, y_va = X.loc[va_ids].values, y.loc[va_ids].values
            va_pos = [X.index.get_loc(sid) for sid in va_ids]

            hp, hpr, _ = run_tuned_hybrid_fold(X_tr, y_tr, X_va, n_qubits=4, reduction_method="selectkbest", seed=42)
            oof_h_pred[va_pos], oof_h_prob[va_pos] = hp, hpr

            X_tr_r, X_va_r, _ = reduce_fold_features(X_tr, y_tr, X_va, n_components=4, method="selectkbest", seed=42)
            vp, vpr, _ = train_and_predict_vqc(X_tr_r, y_tr, X_va_r, maxiter=25, seed=42)
            oof_v_pred[va_pos], oof_v_prob[va_pos] = vp, vpr

            if f["fold"] == 0:
                fold0_noise = evaluate_noise_robustness(X_tr_r, y_tr, X_va_r, y_va, n_qubits=4)

        m_h = compute_classification_metrics(y.values, oof_h_pred, oof_h_prob)
        m_v = compute_classification_metrics(y.values, oof_v_pred, oof_v_prob)
        hybrid_results[acc] = {"tuned_hybrid_qsvm_4q": m_h, "variational_qc_4q": m_v}
        noise_results[acc] = fold0_noise

        for mname, mvals, pr, pb in (("tuned_hybrid_qsvm_4q", m_h, oof_h_pred, oof_h_prob), ("variational_qc_4q", m_v, oof_v_pred, oof_v_prob)):
            comp_rows.append({"dataset": acc, "model": mname, **{k: v for k, v in mvals.items() if k != "confusion_matrix"}})
            oof_rows.append(pd.DataFrame({"dataset": acc, "model": mname, "sample_id": X.index, "y_true": y.values, "y_pred": pr, "y_prob": pb}))

    save_json(hybrid_results, s5_dir / "hybrid_model_results.json")
    save_json(noise_results, s5_dir / "noise_experiment_results.json")
    save_json({"4_qubits": compare_circuit_optimizations(4)}, s5_dir / "circuit_resource_comparison.json")
    save_json(noise_results, s5_dir / "robustness_analysis.json")
    save_json(generate_hardware_feasibility_report(), s5_dir / "hardware_feasibility_report.json")
    pd.DataFrame(comp_rows).to_csv(s5_dir / "classical_quantum_hybrid_comparison.csv", index=False)
    pd.concat(oof_rows, ignore_index=True).to_csv(s5_dir / "oof_predictions.csv", index=False)
    save_json({"stage": "05", "seed": 42, "datasets": ["GSE148663", "GSE214344"]}, s5_dir / "experiment_manifest.json")
    save_json({"GSE214344": "N=12 very small cohort", "simulator": "Noiseless Statevector + Kraus noise model; no real hardware"}, s5_dir / "limitations_and_uncertainty.json")
    (s5_dir / "stage05_completion_report.html").write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Stage 05 Report</title></head>"
        "<body><h1>Q-Cancer Intelligence &mdash; Stage 05 Hybrid, Noise &amp; Hardware Feasibility</h1>"
        "<p>Completed Stage 04 integrity audit, tuned hybrid QSVM, VQC, noise simulation, circuit optimization, and hardware feasibility.</p>"
        "</body></html>",
        encoding="utf-8",
    )
    logger.info("Stage 05 complete.")


if __name__ == "__main__":
    main()

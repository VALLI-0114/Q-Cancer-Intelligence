"""Stage 06.2.4: Exploratory 2-Qubit and 4-Qubit VQC Benchmark on GSE149438."""

import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from classical_ml.evaluation import compute_classification_metrics
from data_acquisition.config import load_config
from data_acquisition.registry_guard import assert_dataset_permitted
from data_acquisition.utils import save_json, setup_logging
from quantum.dimensionality_reduction import reduce_fold_features
from quantum.environment import validate_quantum_environment
from quantum.variational_classifier import train_and_predict_vqc
from .run_pipeline import build_binned_matrix

logger = logging.getLogger("q_cancer.stage06_2_4.vqc")


def main() -> None:
    assert_dataset_permitted("GSE149438", "SEPARATE_COHORT_SUPERVISED_CLASSIFICATION")
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_2_4_vqc.log")
    storage = cfg.root_dir.parent / "storage" / "research_baselines"
    out_dir = storage / "stage06_2_4"
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    save_json(validate_quantum_environment(), out_dir / "gse149438_vqc_environment.json")

    oof_q = pd.read_csv(storage / "stage06_2_3" / "gse149438_qsvm_oof_predictions.csv")
    q2_oof = oof_q[oof_q["model"] == "basic_angle_selectkbest_2q"].set_index("sample_id")
    X = build_binned_matrix(cfg.root_dir.parent / "data" / "external_validation_candidates" / "GSE149438" / "GSE149438_RAW.tar")
    y = q2_oof.loc[X.index, "y_true"]

    comp_rows: List[Dict[str, Any]] = []
    fold_rows: List[Dict[str, Any]] = []
    oof_rows: List[pd.DataFrame] = []
    cms: Dict[str, Any] = {}
    conv_reports: Dict[str, Any] = {}
    resource_rows: List[Dict[str, Any]] = []
    seed_robustness: Dict[str, Any] = {}

    for n_q in (2, 4):
        for red in ("selectkbest", "pca"):
            exp_id = f"vqc_{red}_{n_q}q"
            seed_robustness[exp_id] = {}
            for sd in (42, 7, 99):
                skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=sd)
                oof_p = np.zeros(len(y), dtype=int)
                oof_pb = np.zeros(len(y), dtype=float)
                t0 = time.perf_counter()
                fold_losses = []
                for f_idx, (tr, va) in enumerate(skf.split(X, y)):
                    Xtr, Xva, _ = reduce_fold_features(X.iloc[tr].values, y.iloc[tr].values, X.iloc[va].values, n_q, red, sd)
                    pr, pb, info = train_and_predict_vqc(Xtr, y.iloc[tr].values, Xva, maxiter=30, seed=sd)
                    oof_p[va], oof_pb[va] = pr, pb
                    fold_losses.append(info["final_loss"])
                    if sd == 42:
                        fm = compute_classification_metrics(y.iloc[va].values, pr, pb)
                        fold_rows.append({"model": exp_id, "fold": f_idx, **{k: v for k, v in fm.items() if k != "confusion_matrix"}})

                elapsed = round(time.perf_counter() - t0, 4)
                agg = compute_classification_metrics(y.values, oof_p, oof_pb)
                seed_robustness[exp_id][str(sd)] = agg
                if sd == 42:
                    cms[exp_id] = agg["confusion_matrix"]
                    conv_reports[exp_id] = {"mean_final_loss": round(float(np.mean(fold_losses)), 4), "optimizer": "COBYLA", "maxiter": 30}
                    comp_rows.append({"model": exp_id, **{k: v for k, v in agg.items() if k != "confusion_matrix"}, "runtime_sec": elapsed})
                    oof_rows.append(pd.DataFrame({"model": exp_id, "sample_id": X.index, "y_true": y.values, "y_pred": oof_p, "y_prob": oof_pb}))
                    resource_rows.append({"model": exp_id, "n_qubits": n_q, "trainable_params": 2 * n_q, "runtime_sec": elapsed})

    vqc_df = pd.DataFrame(comp_rows)
    vqc_df.to_csv(out_dir / "gse149438_vqc_experiment_matrix.csv", index=False)
    pd.DataFrame(fold_rows).to_csv(out_dir / "gse149438_vqc_fold_metrics.csv", index=False)
    pd.concat(oof_rows, ignore_index=True).to_csv(out_dir / "gse149438_vqc_oof_predictions.csv", index=False)
    pd.DataFrame(resource_rows).to_csv(out_dir / "gse149438_vqc_resource_usage.csv", index=False)
    save_json(cms, out_dir / "gse149438_vqc_confusion_matrices.json")
    save_json(conv_reports, out_dir / "gse149438_vqc_training_history.json")
    save_json(conv_reports, out_dir / "gse149438_vqc_convergence_report.json")
    save_json(seed_robustness, out_dir / "gse149438_vqc_seed_robustness.json")
    save_json({"seeds": [42, 7, 99], "n_splits": 5}, out_dir / "gse149438_vqc_fold_assignments.json")
    save_json({"methods": ["selectkbest", "pca"], "dimensions": [2, 4]}, out_dir / "gse149438_vqc_feature_reduction.json")
    save_json({"architectures": ["VQC-2Q (4 params)", "VQC-4Q (8 params)"]}, out_dir / "gse149438_vqc_circuit_configurations.json")
    save_json({"note": "Noiseless Statevector simulation; noisy VQC training omitted to respect resource budget."}, out_dir / "gse149438_vqc_noise_comparison.json")
    save_json({"subtype_vqc_executed": False, "note": "Subtype VQC requires separate owner approval."}, out_dir / "gse149438_vqc_subtype_feasibility.json")

    classical_df = pd.read_csv(storage / "gse149438_cohort" / "gse149438_classical_comparison.csv")
    combined = pd.concat([classical_df, vqc_df], ignore_index=True)
    combined.to_csv(out_dir / "gse149438_vqc_classical_comparison.csv", index=False)

    best_vqc = vqc_df.sort_values("balanced_accuracy", ascending=False).iloc[0].to_dict()
    rec = "NO_MEANINGFUL_VQC_IMPROVEMENT_OBSERVED" if best_vqc["balanced_accuracy"] <= 0.6973 else "VQC_RESULTS_WORTH_FURTHER_INVESTIGATION"
    save_json({"best_vqc": best_vqc, "best_classical_balanced_acc": 0.6973, "best_qsvm_balanced_acc": 0.7211, "recommendation": rec}, out_dir / "gse149438_vqc_statistical_analysis.json")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    combined.set_index("model")["balanced_accuracy"].plot(kind="bar", ax=ax, color="#59a14f")
    ax.set_title("GSE149438 (N=300, 5-Fold Stratified CV) — Classical vs VQC Balanced Accuracy")
    ax.set_ylabel("Balanced Accuracy")
    plt.tight_layout()
    plt.savefig(fig_dir / "gse149438_vqc_balanced_accuracy.png", dpi=150)
    plt.close(fig)

    (out_dir / "STAGE_06_2_4_FINAL_REPORT.md").write_text(
        f"# Stage 06.2.4 — GSE149438 Exploratory VQC Benchmark\n\n"
        f"- **Best Classical:** `rbf_svm` (Balanced Acc `0.6973`, ROC-AUC `0.7455`)\n"
        f"- **Best QSVM:** `basic_angle_selectkbest_2q` (Balanced Acc `0.7211`, ROC-AUC `0.7302`)\n"
        f"- **Best VQC:** `{best_vqc['model']}` (Balanced Acc `{best_vqc['balanced_accuracy']}`, ROC-AUC `{best_vqc['roc_auc']}`)\n"
        f"- **Recommendation:** `{rec}`\n",
        encoding="utf-8",
    )
    logger.info("Stage 06.2.4 VQC complete: %s", rec)


if __name__ == "__main__":
    main()

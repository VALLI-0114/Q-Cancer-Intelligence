"""Stage 06.2.3: Exploratory QSVM Benchmark on GSE149438 (EpiPanGI Dx)."""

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
from quantum.circuit_builder import get_circuit_and_resources
from quantum.dimensionality_reduction import reduce_fold_features
from quantum.environment import validate_quantum_environment
from quantum.noise_models import compute_noisy_kernel
from quantum.qsvm import train_and_predict_qsvm
from quantum.quantum_kernel import compute_fidelity_kernel
from research.stage06_1_6.pipeline import _fetch_geo_gsm_quick
from .run_pipeline import build_binned_matrix

logger = logging.getLogger("q_cancer.stage06_2_3.qsvm")


def main() -> None:
    assert_dataset_permitted("GSE149438", "SEPARATE_COHORT_SUPERVISED_CLASSIFICATION")
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_2_3_qsvm.log")
    storage = cfg.root_dir.parent / "storage" / "research_baselines"
    out_dir = storage / "stage06_2_3"
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Environment
    env_rep = validate_quantum_environment()
    save_json(env_rep, out_dir / "gse149438_qsvm_environment.json")

    # Step 2: Dataset
    gsms = _fetch_geo_gsm_quick("GSE149438")
    labels = {
        g["gsm_accession"]: (0 if any(c.lower().startswith("tissue:") and c.split(":", 1)[1].strip() == "Normal" for c in g.get("characteristics", [])) else 1)
        for g in gsms
    }
    tar_path = cfg.root_dir.parent / "data" / "external_validation_candidates" / "GSE149438" / "GSE149438_RAW.tar"
    X = build_binned_matrix(tar_path)
    y = pd.Series([labels[s] for s in X.index], index=X.index, name="label")

    # Step 3: Identical 5-fold StratifiedKFold (seed=42)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    splits = list(skf.split(X, y))
    fold_info = [
        {"fold": i, "train_count": len(tr), "test_count": len(va)}
        for i, (tr, va) in enumerate(splits)
    ]
    save_json({"n_splits": 5, "seed": 42, "folds": fold_info}, out_dir / "gse149438_qsvm_fold_assignments.json")

    # Step 4-7: QSVM Experimental Matrix (2, 4, 6, 8 qubits x pca/selectkbest x basic_angle/entangling_angle)
    comp_rows: List[Dict[str, Any]] = []
    fold_rows: List[Dict[str, Any]] = []
    oof_rows: List[pd.DataFrame] = []
    cms: Dict[str, Any] = {}
    kernel_diags: Dict[str, Any] = {}
    resource_rows: List[Dict[str, Any]] = []

    for n_q in (2, 4, 6, 8):
        for red in ("pca", "selectkbest"):
            for ctype in ("basic_angle", "entangling_angle"):
                exp_id = f"{ctype}_{red}_{n_q}q"
                res = get_circuit_and_resources(n_q, circuit_type=ctype)
                oof_pred = np.zeros(len(y), dtype=int)
                oof_prob = np.zeros(len(y), dtype=float)
                t0 = time.perf_counter()

                for f_idx, (tr, va) in enumerate(splits):
                    X_tr_r, X_va_r, _ = reduce_fold_features(X.iloc[tr].values, y.iloc[tr].values, X.iloc[va].values, n_components=n_q, method=red, seed=42)
                    K_tr, K_va, k_val = compute_fidelity_kernel(res["circuit"], X_tr_r, X_va_r)
                    pr, pb, _, _ = train_and_predict_qsvm(K_tr, y.iloc[tr].values, K_va, C=1.0, seed=42)
                    oof_pred[va], oof_prob[va] = pr, pb
                    fm = compute_classification_metrics(y.iloc[va].values, pr, pb)
                    fold_rows.append({"model": exp_id, "fold": f_idx, **{k: v for k, v in fm.items() if k != "confusion_matrix"}})
                    if f_idx == 0:
                        kernel_diags[exp_id] = k_val

                elapsed = round(time.perf_counter() - t0, 4)
                agg = compute_classification_metrics(y.values, oof_pred, oof_prob)
                cms[exp_id] = agg["confusion_matrix"]
                comp_rows.append({"model": exp_id, **{k: v for k, v in agg.items() if k != "confusion_matrix"}, "runtime_sec": elapsed})
                oof_rows.append(pd.DataFrame({"model": exp_id, "sample_id": X.index, "y_true": y.values, "y_pred": oof_pred, "y_prob": oof_prob}))
                resource_rows.append({"model": exp_id, "n_qubits": n_q, "depth": res["depth"], "gate_counts": str(res["gate_counts"]), "runtime_sec": elapsed})

    # Step 9: Illustrative Noise Comparison (4q entangling_angle selectkbest, fold 0)
    tr0, va0 = splits[0]
    X_tr0, X_va0, _ = reduce_fold_features(X.iloc[tr0].values, y.iloc[tr0].values, X.iloc[va0].values, n_components=4, method="selectkbest", seed=42)
    qc4 = get_circuit_and_resources(4, "entangling_angle")["circuit"]
    K_tr_n, K_va_n, n_info = compute_noisy_kernel(qc4, X_tr0, X_va0, depol_prob=0.05, readout_err=0.05)
    pr_n, _, _, _ = train_and_predict_qsvm(K_tr_n, y.iloc[tr0].values, K_va_n, C=1.0, seed=42)
    save_json({"illustrative_noise": n_info, "fold0_noisy_acc": round(float(np.mean(pr_n == y.iloc[va0].values)), 4)}, out_dir / "gse149438_qsvm_noise_comparison.json")

    # Save all required deliverables
    q_comp_df = pd.DataFrame(comp_rows)
    q_comp_df.to_csv(out_dir / "gse149438_qsvm_experiment_matrix.csv", index=False)
    pd.DataFrame(fold_rows).to_csv(out_dir / "gse149438_qsvm_fold_metrics.csv", index=False)
    pd.concat(oof_rows, ignore_index=True).to_csv(out_dir / "gse149438_qsvm_oof_predictions.csv", index=False)
    pd.DataFrame(resource_rows).to_csv(out_dir / "gse149438_qsvm_resource_usage.csv", index=False)
    save_json(cms, out_dir / "gse149438_qsvm_confusion_matrices.json")
    save_json(kernel_diags, out_dir / "gse149438_qsvm_kernel_diagnostics.json")
    save_json({"methods": ["pca", "selectkbest"], "dimensions": [2, 4, 6, 8]}, out_dir / "gse149438_qsvm_feature_reduction.json")
    save_json({"feature_maps": ["basic_angle (RY)", "entangling_angle (RY+CX+RZ)"]}, out_dir / "gse149438_qsvm_feature_maps.json")
    save_json({"subtype_qsvm_executed": False, "note": "EAC N=12 too small; kept separate."}, out_dir / "gse149438_qsvm_subtype_feasibility.json")

    classical_df = pd.read_csv(storage / "gse149438_cohort" / "gse149438_classical_comparison.csv")
    combined = pd.concat([classical_df, q_comp_df], ignore_index=True)
    combined.to_csv(out_dir / "gse149438_qsvm_classical_comparison.csv", index=False)

    best_q = q_comp_df.sort_values("balanced_accuracy", ascending=False).iloc[0].to_dict()
    rec = "NO_MEANINGFUL_QUANTUM_IMPROVEMENT_OBSERVED" if best_q["balanced_accuracy"] <= 0.6973 else "QUANTUM_RESULTS_WORTH_FURTHER_INVESTIGATION"
    save_json({"best_qsvm": best_q, "best_classical_balanced_acc": 0.6973, "recommendation": rec}, out_dir / "gse149438_qsvm_comparison.json")

    # Plot Balanced Accuracy comparison
    fig, ax = plt.subplots(figsize=(8, 4.5))
    combined.set_index("model")["balanced_accuracy"].plot(kind="bar", ax=ax, color="#4c78a8")
    ax.set_title("GSE149438 (N=300, 5-Fold Stratified CV) — Balanced Accuracy")
    ax.set_ylabel("Balanced Accuracy")
    plt.tight_layout()
    plt.savefig(fig_dir / "gse149438_balanced_accuracy_comparison.png", dpi=150)
    plt.close(fig)

    (out_dir / "STAGE_06_2_3_FINAL_REPORT.md").write_text(
        f"# Stage 06.2.3 — GSE149438 Exploratory QSVM Benchmark\n\n"
        f"- **Best Classical:** `rbf_svm` (Balanced Acc `0.6973`, ROC-AUC `0.7455`)\n"
        f"- **Best QSVM:** `{best_q['model']}` (Balanced Acc `{best_q['balanced_accuracy']}`, ROC-AUC `{best_q['roc_auc']}`)\n"
        f"- **Recommendation:** `{rec}`\n",
        encoding="utf-8",
    )
    logger.info("Stage 06.2.3 QSVM benchmark complete: %s", rec)


if __name__ == "__main__":
    main()

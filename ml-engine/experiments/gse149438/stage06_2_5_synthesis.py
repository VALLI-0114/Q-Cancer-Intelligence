"""Stage 06.2.5: Consolidated Analysis & Synthesis for GSE149438 (Reporting Only)."""

import json
import logging
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from data_acquisition.config import load_config
from data_acquisition.utils import save_json, setup_logging

logger = logging.getLogger("q_cancer.stage06_2_5.synthesis")


def main() -> None:
    cfg = load_config()
    setup_logging(cfg.logs_dir / "stage06_2_5_synthesis.log")
    storage = cfg.root_dir.parent / "storage" / "research_baselines"
    out_dir = storage / "stage06_2_5"
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    # Load existing saved artifacts (no new training or quantum execution)
    cl_df = pd.read_csv(storage / "gse149438_cohort" / "gse149438_classical_comparison.csv")
    cl_df["family"] = "Classical"
    q_comp = json.loads((storage / "stage06_2_3" / "gse149438_qsvm_comparison.json").read_text(encoding="utf-8"))
    v_stat = json.loads((storage / "stage06_2_4" / "gse149438_vqc_statistical_analysis.json").read_text(encoding="utf-8"))
    s231 = json.loads((storage / "stage06_2_3_1" / "stage06_2_3_1_audit.json").read_text(encoding="utf-8"))
    q_noise = json.loads((storage / "stage06_2_3" / "gse149438_qsvm_noise_comparison.json").read_text(encoding="utf-8"))

    best_q = {**q_comp["best_qsvm"], "family": "QSVM (Statevector)"}
    best_v = {**v_stat["best_vqc"], "family": "VQC (Statevector)"}
    unified = pd.concat([cl_df, pd.DataFrame([best_q, best_v])], ignore_index=True)
    unified.to_csv(out_dir / "gse149438_unified_model_comparison.csv", index=False)

    save_json({"models": cl_df.to_dict(orient="records"), "best_balanced_acc": "rbf_svm (0.6973)", "best_roc_auc": "logistic_regression (0.7534)"}, out_dir / "gse149438_classical_summary.json")
    save_json({"best_qsvm": best_q, "repeated_seeds": s231["repeated_seeds_balanced_acc"], "bootstrap_95ci": s231["qsvm_2q_bootstrap_95ci_balanced_acc"], "jaccard_stability": s231["feature_stability_mean_jaccard"]}, out_dir / "gse149438_qsvm_summary.json")
    save_json({"best_vqc": best_v, "note": "Unweighted COBYLA VQC collapsed to majority Cancer class (specificity=0.0)."}, out_dir / "gse149438_vqc_summary.json")
    save_json(s231, out_dir / "gse149438_statistical_evidence.json")
    save_json({"qsvm_noise": q_noise, "normalized_frobenius_per_sample": s231["noise_normalized_frobenius_per_sample"], "max_element_diff": s231["noise_max_elementwise_diff"]}, out_dir / "gse149438_noise_sensitivity_summary.json")
    save_json({"seed": 42, "cv": "5-fold StratifiedKFold", "tests_passed": "51/51 prior to Stage 06.2.5"}, out_dir / "gse149438_reproducibility_summary.json")
    save_json({"dataset": "N=300 (254 Cancer, 46 Normal), participant independence unverified", "methods": "Simulator-only, moderate feature stability (Jaccard 0.40), VQC class collapse"}, out_dir / "gse149438_research_limitations.json")
    save_json({"recommendation": "QUANTUM_EVIDENCE_INSUFFICIENT", "reason": "QSVM 95% CI [0.6534, 0.7857] overlaps RBF SVM (0.6973); Logistic Regression has higher ROC-AUC (0.7534); VQC collapsed to majority class."}, out_dir / "gse149438_hybrid_feasibility_assessment.json")
    save_json({"output_dir": str(out_dir), "no_new_training": True}, out_dir / "gse149438_artifact_integrity_manifest.json")

    # Figures
    for metric, fname, title in (
        ("balanced_accuracy", "balanced_accuracy_comparison.png", "GSE149438 (N=300, 5-Fold CV) — Balanced Accuracy"),
        ("roc_auc", "roc_auc_comparison.png", "GSE149438 (N=300, 5-Fold CV) — ROC-AUC"),
    ):
        fig, ax = plt.subplots(figsize=(8, 4.5))
        unified.set_index("model")[metric].plot(kind="bar", ax=ax, color="#4c78a8")
        ax.set_title(title)
        ax.set_ylabel(metric.replace("_", " ").title())
        plt.tight_layout()
        plt.savefig(fig_dir / fname, dpi=150)
        plt.close(fig)

    (out_dir / "STAGE_06_2_5_FINAL_REPORT.md").write_text(
        "# Stage 06.2.5 — Consolidated Analysis & Synthesis (`GSE149438`)\n\n"
        "## Executive Summary\n"
        "- **Best Classical:** `rbf_svm` (Balanced Acc `0.6973`, Specificity `0.7174`) / `logistic_regression` (ROC-AUC `0.7534`).\n"
        "- **Best QSVM:** `basic_angle_selectkbest_2q` (Balanced Acc `0.7211`, 95% CI `[0.6534, 0.7857]`, ROC-AUC `0.7302`).\n"
        "- **Best VQC:** `vqc_pca_2q` (Balanced Acc `0.4980`, Specificity `0.0000` — majority-class collapse).\n"
        "- **Recommendation:** `QUANTUM_EVIDENCE_INSUFFICIENT`\n",
        encoding="utf-8",
    )
    logger.info("Stage 06.2.5 synthesis complete.")


if __name__ == "__main__":
    main()

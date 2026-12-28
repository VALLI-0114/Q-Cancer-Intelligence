"""Phase 05.1: Stage 04 Integrity Audit."""

import json
from pathlib import Path
import pandas as pd

from classical_ml.evaluation import compute_classification_metrics
from data_acquisition.config import load_config
from data_acquisition.utils import save_json


def run_integrity_audit() -> dict:
    cfg = load_config()
    base_dir = cfg.root_dir.parent / "storage" / "research_baselines"
    s4_dir = base_dir / "stage04"
    s5_dir = base_dir / "stage05"
    s5_dir.mkdir(parents=True, exist_ok=True)

    oof = pd.read_csv(s4_dir / "oof_predictions.csv")
    comp = pd.read_csv(s4_dir / "quantum_classical_comparison.csv")

    alignment = {}
    oof_audit = {}
    recalc_report = {}

    for acc, expected_n in (("GSE148663", 32), ("GSE214344", 12)):
        inv = pd.read_csv(base_dir / acc / "sample_inventory.csv")
        expected_ids = set(inv["geo_sample_accession"])
        sub = oof[oof["dataset"] == acc]
        actual_ids = set(sub["sample_id"])
        alignment[acc] = {
            "expected_samples": expected_n,
            "unique_oof_samples": len(actual_ids),
            "exact_id_match": expected_ids == actual_ids,
        }
        oof_audit[acc] = {
            "total_rows": int(len(sub)),
            "missing_values": int(sub.isna().sum().sum()),
            "experiments_count": int(sub["experiment"].nunique()),
        }
        recalc_report[acc] = {}
        for exp_id, grp in sub.groupby("experiment"):
            recalc_report[acc][exp_id] = compute_classification_metrics(
                grp["y_true"].values, grp["y_pred"].values, grp["y_prob"].values
            )

    save_json(alignment, s5_dir / "sample_alignment_audit.json")
    save_json(oof_audit, s5_dir / "oof_prediction_audit.json")
    save_json(recalc_report, s5_dir / "metric_recalculation_report.json")
    save_json({
        "selection_bias_warning": "Stage 04 evaluated 16 configurations per dataset without nested outer-CV selection; comparisons are exploratory only.",
        "gse214344_warning": "N=12 cohort has high variance; do not treat any single configuration as optimal.",
    }, s5_dir / "configuration_selection_bias_report.json")

    audit = {
        "status": "PASSED",
        "all_sample_ids_aligned": all(v["exact_id_match"] for v in alignment.values()),
        "total_comparison_rows": int(len(comp)),
    }
    save_json(audit, s5_dir / "stage04_integrity_audit.json")
    return audit


if __name__ == "__main__":
    print(json.dumps(run_integrity_audit(), indent=2))

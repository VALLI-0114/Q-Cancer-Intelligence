"""Biological sample-type separation and platform compatibility."""

from typing import Any, Dict, List
import pandas as pd


BIOLOGICAL_GROUPS = {
    "GSE148663": {"group": "Group A — Blood-derived leukocyte DNA", "sample_type": "Peripheral blood leukocyte DNA", "platform": "GPL13534"},
    "GSE214344": {"group": "Group B — Plasma-derived cfDNA", "sample_type": "Plasma-derived cfDNA", "platform": "GPL21145"},
    "GSE97932": {"group": "Group C — Serum-derived cfDNA", "sample_type": "Serum-derived DNA", "platform": "GPL16791"},
    "GSE207998": {"group": "Group D — Tumour-tissue DNA", "sample_type": "Tumour tissue", "platform": "GPL21145 / GPL13534"},
}


def build_platform_compatibility_matrix(out_csv: str) -> pd.DataFrame:
    """Create pairwise compatibility matrix across all 4 GEO datasets."""
    accs = list(BIOLOGICAL_GROUPS.keys())
    rows: List[Dict[str, Any]] = []
    for a in accs:
        for b in accs:
            if a == b:
                decision = "COMPATIBLE_WITH_RESTRICTIONS"
            elif BIOLOGICAL_GROUPS[a]["sample_type"] != BIOLOGICAL_GROUPS[b]["sample_type"]:
                decision = "INCOMPATIBLE"
            else:
                decision = "PARTIALLY_COMPATIBLE"
            rows.append({"dataset_a": a, "dataset_b": b, "compatibility": decision})
    df = pd.DataFrame(rows)
    df.to_csv(out_csv, index=False)
    return df

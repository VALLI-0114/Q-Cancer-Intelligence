"""Sample metadata extraction, label normalization, and biological sample-type classification."""

import logging
from pathlib import Path
import re
from typing import Any, Dict, List, Tuple
import pandas as pd

from .geo_client import GeoSeriesRecord
from .utils import save_json

logger = logging.getLogger("q_cancer.data_acquisition.metadata_extractor")


def classify_sample_type(source_name: str, characteristics: str, title: str) -> str:
    """Classify biological sample material without mixing incompatible origins."""
    text = f"{source_name} {characteristics} {title}".lower()

    if any(k in text for k in ("cfdna", "cell-free dna", "cell free dna", "ctdna", "circulating tumor dna", "circulating tumour dna")):
        if "serum" in text:
            return "Serum-derived DNA"
        return "Plasma-derived cfDNA"
    if "plasma" in text:
        return "Plasma-derived cfDNA"
    if "serum" in text:
        return "Serum-derived DNA"
    if any(k in text for k in ("leukocyte", "pbmc", "buffy coat", "white blood cell", "wbc")):
        return "Peripheral blood leukocyte DNA"
    if "whole blood" in text:
        return "Whole blood"
    if any(k in text for k in ("tumor", "tumour", "biopsy", "resection", "ffpe", "primary tissue", "adjacent normal", "tissue")):
        return "Tumour tissue"
    if any(k in text for k in ("blood", "saliva", "urine")):
        return "Other"
    return "Unknown"


def extract_disease_label(characteristics: str, source_name: str, title: str) -> Tuple[str, str, str]:
    """Extract disease label conservatively without fabricating healthy controls.

    Returns:
        (extracted_label, verified_label, label_verification_status)
    """
    text = f"{characteristics} {source_name} {title}".lower()

    healthy_patterns = (
        r"\bhealthy\b",
        r"\bnormal\s+control\b",
        r"\bhealthy\s+control\b",
        r"\bnon-cancer\b",
        r"\bno\s+cancer\b",
        r"\bcontrol\s+donor\b",
        r"\bbenign\b",
    )
    cancer_patterns = (
        r"\bcancer\b",
        r"\bcarcinoma\b",
        r"\btumor\b",
        r"\btumour\b",
        r"\btnbc\b",
        r"\bmetastatic\b",
        r"\bmalignant\b",
        r"\badenocarcinoma\b",
        r"\bsquamous\b",
        r"\bnsclc\b",
        r"\bsclc\b",
    )

    is_healthy = any(re.search(p, text) for p in healthy_patterns)
    is_cancer = any(re.search(p, text) for p in cancer_patterns)

    if is_cancer and not is_healthy:
        return "Cancer", "Cancer", "VERIFIED_FROM_GEO_METADATA"
    if is_healthy and not is_cancer:
        return "Healthy control", "Healthy control", "VERIFIED_FROM_GEO_METADATA"
    if is_cancer and is_healthy:
        return "Unverified", "Unverified", "REQUIRES_MANUAL_REVIEW"
    if any(k in text for k in ("disease", "lesion", "nodule", "inflammation")):
        return "Other disease", "Unverified", "REQUIRES_MANUAL_REVIEW"
    return "Unknown", "Unverified", "UNVERIFIED"


def _extract_characteristic_value(chars: List[str], keys: Tuple[str, ...]) -> str:
    """Extract a specific key: value pair from GEO characteristics list."""
    for c in chars:
        lower = c.lower()
        for k in keys:
            if lower.startswith(f"{k}:"):
                return c.split(":", 1)[1].strip()
    return ""


def extract_metadata(
    series: GeoSeriesRecord,
    cancer_category: str,
    output_csv: Path,
    report_dir: Path,
) -> pd.DataFrame:
    """Extract sample-level metadata CSV and sample-type mapping report."""
    gse = series.gse_object
    rows: List[Dict[str, Any]] = []
    pub_ref = "; ".join(series.pubmed_ids) if series.pubmed_ids else ""

    for gsm_id, gsm in gse.gsms.items():
        m = gsm.metadata
        title = "; ".join(m.get("title", [""]))
        source_name = "; ".join(m.get("source_name_ch1", [""]))
        organism = "; ".join(m.get("organism_ch1", [""]))
        chars_list = m.get("characteristics_ch1", [])
        characteristics = " | ".join(chars_list)
        platform_id = "; ".join(m.get("platform_id", [""]))
        platform_title = series.platforms.get(platform_id, {}).get("title", "")
        supp_files = "; ".join(m.get("supplementary_file", []))

        tissue_type = _extract_characteristic_value(chars_list, ("tissue", "tissue type", "sample type")) or source_name
        treatment_status = _extract_characteristic_value(chars_list, ("treatment", "therapy", "drug"))
        cancer_subtype = _extract_characteristic_value(chars_list, ("subtype", "histology", "stage", "grade"))
        sample_type = classify_sample_type(source_name, characteristics, title)
        extracted_label, verified_label, verif_status = extract_disease_label(characteristics, source_name, title)

        rows.append(
            {
                "geo_accession": series.accession,
                "sample_id": gsm_id,
                "title": title,
                "source_name": source_name,
                "organism": organism,
                "characteristics": characteristics,
                "tissue_type": tissue_type,
                "sample_type": sample_type,
                "disease_status": extracted_label,
                "cancer_type": cancer_category if extracted_label == "Cancer" else "",
                "cancer_subtype": cancer_subtype,
                "sample_origin": source_name,
                "platform_id": platform_id,
                "platform_title": platform_title,
                "treatment_status": treatment_status,
                "supplementary_file": supp_files,
                "publication_reference": pub_ref,
                "original_study_description": series.title,
                "extracted_label": extracted_label,
                "verified_label": verified_label,
                "label_verification_status": verif_status,
            }
        )

    df = pd.DataFrame(rows)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False, encoding="utf-8")
    logger.info("Saved %d sample metadata rows to %s", len(df), output_csv)

    sample_type_counts = df["sample_type"].value_counts().to_dict() if not df.empty else {}
    label_counts = df["verified_label"].value_counts().to_dict() if not df.empty else {}
    mapping_report = {
        "geo_accession": series.accession,
        "total_samples": len(df),
        "sample_type_distribution": sample_type_counts,
        "verified_label_distribution": label_counts,
        "platforms": series.platforms,
        "sra_relations": series.sra_relations,
    }
    save_json(mapping_report, report_dir / f"{series.accession}_sample_type_report.json")
    return df

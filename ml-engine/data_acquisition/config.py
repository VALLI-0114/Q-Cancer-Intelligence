"""Configuration loader for Q-Cancer Intelligence Stage 01."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List
import yaml


ML_ENGINE_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = ML_ENGINE_ROOT / "configs" / "datasets.yaml"


@dataclass
class DatasetConfig:
    """Configuration for a single GEO dataset."""

    accession: str
    cancer_category: str
    research_description: str
    official_geo_url: str
    expected_sample_types_hypothesis: List[str]
    download_dir: Path
    metadata_output_path: Path
    download_status: str = "PENDING"
    research_notes: str = ""


@dataclass
class PipelineConfig:
    """Global paths and dataset configurations."""

    root_dir: Path = ML_ENGINE_ROOT
    datasets: Dict[str, DatasetConfig] = field(default_factory=dict)
    metadata_dir: Path = ML_ENGINE_ROOT / "metadata"
    inventory_dir: Path = ML_ENGINE_ROOT / "inventory"
    validation_dir: Path = ML_ENGINE_ROOT / "validation"
    logs_dir: Path = ML_ENGINE_ROOT / "logs"


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> PipelineConfig:
    """Load datasets.yaml and resolve relative paths against ml-engine root."""
    with open(config_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    datasets: Dict[str, DatasetConfig] = {}
    for acc, entry in raw.get("datasets", {}).items():
        datasets[acc] = DatasetConfig(
            accession=entry["accession"],
            cancer_category=entry.get("cancer_category", "Unknown"),
            research_description=entry.get("research_description", "").strip(),
            official_geo_url=entry.get("official_geo_url", ""),
            expected_sample_types_hypothesis=entry.get(
                "expected_sample_types_hypothesis", []
            ),
            download_dir=ML_ENGINE_ROOT / entry["download_dir"],
            metadata_output_path=ML_ENGINE_ROOT / entry["metadata_output_path"],
            download_status=entry.get("download_status", "PENDING"),
            research_notes=entry.get("research_notes", "").strip(),
        )

    return PipelineConfig(datasets=datasets)

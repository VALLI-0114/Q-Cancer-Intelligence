"""Tests for dataset_inventory."""

from pathlib import Path
from data_acquisition.dataset_inventory import build_inventory_entry, save_inventory


def test_inventory_generation(tmp_path: Path):
    dl_dir = tmp_path / "GSE99999"
    dl_dir.mkdir()
    (dl_dir / "test.txt").write_bytes(b"12345")

    val_rep = {
        "validation_status": "PASSED",
        "research_suitability": "EXPLORATORY_ONLY",
        "inspections": [{"file_format": "TSV_OR_TXT"}],
        "metadata_quality": {
            "total_samples": 2,
            "sample_type_distribution": {"Unknown": 2},
            "cancer_samples": 0,
            "healthy_control_samples": 0,
            "unverified_labels": 2,
        },
    }
    entry = build_inventory_entry(
        "GSE99999", "Test Study", "Breast cancer", "https://example.org", dl_dir, val_rep, {"GPL1": {}}, [], "COMPLETED"
    )
    assert entry["downloaded_file_count"] == 1
    assert entry["total_downloaded_size_bytes"] == 5

    inv_dir = tmp_path / "inventory"
    save_inventory([entry], inv_dir)
    assert (inv_dir / "dataset_inventory.json").exists()
    assert (inv_dir / "dataset_inventory.csv").exists()

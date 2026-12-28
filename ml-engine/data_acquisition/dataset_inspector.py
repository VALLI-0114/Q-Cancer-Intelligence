"""Dataset inspection engine supporting tabular, matrix, compressed, and binary GEO files."""

from dataclasses import dataclass, field
import gzip
import logging
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

logger = logging.getLogger("q_cancer.data_acquisition.dataset_inspector")


@dataclass
class FileInspectionResult:
    """Inspection summary for a single downloaded file."""

    file_name: str
    file_extension: str
    file_size_bytes: int
    file_format: str
    num_rows: int = 0
    num_columns: int = 0
    missing_values: int = 0
    duplicate_rows: int = 0
    column_names: List[str] = field(default_factory=list)
    dtypes: Dict[str, str] = field(default_factory=dict)
    notes: str = ""


def _detect_format(path: Path) -> str:
    name = path.name.lower()
    if name.endswith(".idat") or name.endswith(".idat.gz"):
        return "IDAT_BINARY"
    if "series_matrix" in name:
        return "GEO_SERIES_MATRIX"
    if name.endswith(".soft.gz") or name.endswith(".soft"):
        return "GEO_SOFT"
    if name.endswith(".xlsx") or name.endswith(".xls"):
        return "EXCEL"
    if name.endswith(".csv") or name.endswith(".csv.gz"):
        return "CSV"
    if name.endswith(".tsv") or name.endswith(".tsv.gz") or name.endswith(".txt") or name.endswith(".txt.gz"):
        return "TSV_OR_TXT"
    if name.endswith(".tar") or name.endswith(".tar.gz") or name.endswith(".zip"):
        return "ARCHIVE"
    return "OTHER"


def _inspect_series_matrix(path: Path) -> FileInspectionResult:
    """Stream-inspect a GEO Series Matrix .txt.gz file without loading huge tables into RAM."""
    ext = "".join(path.suffixes)
    size = path.stat().st_size
    opener = gzip.open if path.name.endswith(".gz") else open
    row_count = 0
    col_names: List[str] = []
    in_table = False

    try:
        with opener(path, "rt", encoding="utf-8", errors="replace") as f:
            for line in f:
                if line.startswith("!series_matrix_table_begin"):
                    in_table = True
                    continue
                if line.startswith("!series_matrix_table_end"):
                    break
                if in_table:
                    if not col_names:
                        col_names = [c.strip().strip('"') for c in line.rstrip("\r\n").split("\t")]
                    else:
                        row_count += 1
        return FileInspectionResult(
            file_name=path.name,
            file_extension=ext,
            file_size_bytes=size,
            file_format="GEO_SERIES_MATRIX",
            num_rows=row_count,
            num_columns=len(col_names),
            column_names=col_names[:20],
            notes=f"Series matrix table: {row_count} probes/features x {max(0, len(col_names) - 1)} samples",
        )
    except Exception as exc:
        return FileInspectionResult(
            file_name=path.name,
            file_extension=ext,
            file_size_bytes=size,
            file_format="GEO_SERIES_MATRIX",
            notes=f"Error inspecting series matrix: {exc}",
        )


def inspect_file(path: Path, max_sample_rows: int = 5000) -> FileInspectionResult:
    """Inspect a downloaded data file safely."""
    ext = "".join(path.suffixes)
    size = path.stat().st_size
    fmt = _detect_format(path)

    if fmt in ("IDAT_BINARY", "GEO_SOFT", "ARCHIVE", "OTHER"):
        return FileInspectionResult(
            file_name=path.name,
            file_extension=ext,
            file_size_bytes=size,
            file_format=fmt,
            notes="Binary/archive/SOFT file; verified without tabular parsing",
        )

    if fmt == "GEO_SERIES_MATRIX":
        return _inspect_series_matrix(path)

    try:
        if fmt == "EXCEL":
            df = pd.read_excel(path, nrows=max_sample_rows)
        else:
            sep = "," if fmt == "CSV" else "\t"
            df = pd.read_csv(path, sep=sep, nrows=max_sample_rows, low_memory=False)

        return FileInspectionResult(
            file_name=path.name,
            file_extension=ext,
            file_size_bytes=size,
            file_format=fmt,
            num_rows=len(df),
            num_columns=len(df.columns),
            missing_values=int(df.isna().sum().sum()),
            duplicate_rows=int(df.duplicated().sum()),
            column_names=[str(c) for c in df.columns[:20]],
            dtypes={str(k): str(v) for k, v in list(df.dtypes.items())[:20]},
            notes=f"Inspected up to {max_sample_rows} rows",
        )
    except Exception as exc:
        return FileInspectionResult(
            file_name=path.name,
            file_extension=ext,
            file_size_bytes=size,
            file_format=fmt,
            notes=f"Tabular inspection error: {exc}",
        )


def inspect_dataset_directory(download_dir: Path) -> List[Dict[str, Any]]:
    """Inspect all data files in a dataset's download directory."""
    if not download_dir.exists():
        return []
    results = []
    for p in sorted(download_dir.iterdir()):
        if p.is_file() and not p.name.endswith(".part") and p.name != "checksums.json":
            res = inspect_file(p)
            results.append(res.__dict__)
    return results

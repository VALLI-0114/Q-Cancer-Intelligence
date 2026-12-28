"""Supplementary file classification and priority-based selection."""

from dataclasses import dataclass
from typing import List
from urllib.parse import urlparse


@dataclass
class SupplementaryFileInfo:
    """Metadata and download priority for a GEO supplementary file."""

    filename: str
    url: str
    category: str  # series_matrix, processed_matrix, processed_signal, annotation, raw_idat, sra_reference, other
    priority: int  # 1 = high (processed/metadata), 2 = medium (annotation), 3 = low (raw/redundant)
    download_recommended: bool
    notes: str = ""


def classify_supplementary_file(url: str) -> SupplementaryFileInfo:
    """Classify a GEO supplementary file URL and assign download priority."""
    lower = url.lower()
    filename = urlparse(url).path.split("/")[-1] or url

    if "series_matrix" in lower:
        return SupplementaryFileInfo(
            filename=filename,
            url=url,
            category="series_matrix",
            priority=1,
            download_recommended=True,
            notes="Official GEO Series Matrix file",
        )
    if lower.endswith((".idat", ".idat.gz")) or "_raw.tar" in lower or "idat" in lower:
        return SupplementaryFileInfo(
            filename=filename,
            url=url,
            category="raw_idat",
            priority=3,
            download_recommended=False,
            notes="Raw binary/archive IDAT data; recorded for availability (Priority 3)",
        )
    if "sra" in lower or lower.endswith((".fastq.gz", ".fq.gz", ".bam", ".cram")):
        return SupplementaryFileInfo(
            filename=filename,
            url=url,
            category="sra_reference",
            priority=3,
            download_recommended=False,
            notes="Raw sequencing/SRA data; recorded for availability (Priority 3)",
        )
    if any(k in lower for k in ("annotation", "manifest", "gpl", "platform")):
        return SupplementaryFileInfo(
            filename=filename,
            url=url,
            category="annotation",
            priority=2,
            download_recommended=True,
            notes="Platform/sample annotation file",
        )
    if any(k in lower for k in ("matrix", "beta", "methyl", "norm", "processed", "signal", "count", "fpkm", "tpm")):
        return SupplementaryFileInfo(
            filename=filename,
            url=url,
            category="processed_matrix",
            priority=1,
            download_recommended=True,
            notes="Processed methylation/expression matrix or signal file (Priority 1)",
        )
    if lower.endswith((".csv", ".tsv", ".txt", ".xlsx", ".csv.gz", ".tsv.gz", ".txt.gz")):
        return SupplementaryFileInfo(
            filename=filename,
            url=url,
            category="processed_signal",
            priority=1,
            download_recommended=True,
            notes="Tabular supplementary data file (Priority 1)",
        )
    return SupplementaryFileInfo(
        filename=filename,
        url=url,
        category="other",
        priority=2,
        download_recommended=False,
        notes="Unclassified supplementary file; inspect before downloading",
    )


def select_files_to_download(urls: List[str], include_priority_2: bool = True) -> List[SupplementaryFileInfo]:
    """Classify all URLs and return those recommended for download."""
    classified = [classify_supplementary_file(u) for u in urls]
    for item in classified:
        if item.priority == 1:
            item.download_recommended = True
        elif item.priority == 2 and include_priority_2:
            item.download_recommended = True
    return classified

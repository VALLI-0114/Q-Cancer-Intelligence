"""GEO client using GEOparse and official NCBI GEO HTTPS endpoints."""

from dataclasses import dataclass, field
import logging
from pathlib import Path
from typing import Any, Dict, List
import GEOparse

from .downloader import download_file

logger = logging.getLogger("q_cancer.data_acquisition.geo_client")


@dataclass
class GeoSeriesRecord:
    """Structured representation of an official GEO Series (GSE) record."""

    accession: str
    title: str
    summary: str
    overall_design: str
    organism: str
    submission_date: str
    last_update_date: str
    pubmed_ids: List[str] = field(default_factory=list)
    sample_ids: List[str] = field(default_factory=list)
    platforms: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    supplementary_files: List[str] = field(default_factory=list)
    sra_relations: List[str] = field(default_factory=list)
    gse_object: Any = None


def _series_ftp_prefix(accession: str) -> str:
    """Compute NCBI GEO series directory prefix (e.g. GSE97932 -> GSE97nnn)."""
    num = accession.replace("GSE", "")
    prefix = f"GSE{num[:-3]}nnn" if len(num) > 3 else "GSEnnn"
    return f"https://ftp.ncbi.nlm.nih.gov/geo/series/{prefix}/{accession}"


def fetch_geo_series(accession: str, destdir: Path) -> GeoSeriesRecord:
    """Retrieve a GEO Series record using HTTPS-first download and local GEOparse parsing."""
    destdir.mkdir(parents=True, exist_ok=True)
    logger.info("Fetching GEO series %s into %s (HTTPS-first)", accession, destdir)

    soft_url = f"{_series_ftp_prefix(accession)}/soft/{accession}_family.soft.gz"
    soft_path = destdir / f"{accession}_family.soft.gz"
    dl_res = download_file(soft_url, soft_path, max_retries=4, timeout=120)
    if dl_res.status == "FAILED":
        raise RuntimeError(f"Failed to download {soft_url}: {dl_res.error}")

    gse = GEOparse.get_GEO(filepath=str(soft_path), silent=True)
    meta = gse.metadata

    title = "; ".join(meta.get("title", ["Unknown"]))
    summary = " ".join(meta.get("summary", [""]))
    overall_design = " ".join(meta.get("overall_design", [""]))
    organism = "; ".join(meta.get("sample_organism_ch1", meta.get("organism_ch1", ["Unknown"])))
    submission_date = "; ".join(meta.get("submission_date", [""]))
    last_update_date = "; ".join(meta.get("last_update_date", [""]))
    pubmed_ids = meta.get("pubmed_id", [])
    supp_files = list(meta.get("supplementary_file", []))
    relations = meta.get("relation", [])
    sra_relations = [r for r in relations if "SRA" in r or "BioProject" in r]

    # Add official Series Matrix URL
    matrix_url = f"{_series_ftp_prefix(accession)}/matrix/{accession}_series_matrix.txt.gz"
    if matrix_url not in supp_files:
        supp_files.insert(0, matrix_url)

    platforms: Dict[str, Dict[str, Any]] = {}
    for gpl_id, gpl in gse.gpls.items():
        gpl_meta = gpl.metadata
        platforms[gpl_id] = {
            "platform_id": gpl_id,
            "title": "; ".join(gpl_meta.get("title", ["Unknown"])),
            "technology": "; ".join(gpl_meta.get("technology", ["Unknown"])),
            "organism": "; ".join(gpl_meta.get("organism", ["Unknown"])),
        }

    return GeoSeriesRecord(
        accession=accession,
        title=title,
        summary=summary,
        overall_design=overall_design,
        organism=organism,
        submission_date=submission_date,
        last_update_date=last_update_date,
        pubmed_ids=pubmed_ids,
        sample_ids=list(gse.gsms.keys()),
        platforms=platforms,
        supplementary_files=supp_files,
        sra_relations=sra_relations,
        gse_object=gse,
    )

"""Tests for geo_client and supplementary_files."""

from pathlib import Path
from unittest.mock import MagicMock, patch
from data_acquisition.geo_client import _series_ftp_prefix, fetch_geo_series
from data_acquisition.supplementary_files import classify_supplementary_file


def test_series_ftp_prefix():
    assert _series_ftp_prefix("GSE97932") == "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE97nnn/GSE97932"
    assert _series_ftp_prefix("GSE207998") == "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE207nnn/GSE207998"


def test_classify_supplementary_file():
    sm = classify_supplementary_file("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE97nnn/GSE97932/matrix/GSE97932_series_matrix.txt.gz")
    assert sm.category == "series_matrix"
    assert sm.priority == 1
    assert sm.download_recommended is True

    idat = classify_supplementary_file("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE207nnn/GSE207998/suppl/GSE207998_RAW.tar")
    assert idat.category == "raw_idat"
    assert idat.priority == 3
    assert idat.download_recommended is False


def test_fetch_geo_series_local_soft_parsing(tmp_path: Path):
    mock_dl = MagicMock(status="DOWNLOADED", error="")
    mock_gse = MagicMock()
    mock_gse.metadata = {"title": ["Test"], "summary": ["Sum"], "overall_design": ["Des"]}
    mock_gse.gpls = {}
    mock_gse.gsms = {}

    with patch("data_acquisition.geo_client.download_file", return_value=mock_dl), \
         patch("data_acquisition.geo_client.GEOparse.get_GEO", return_value=mock_gse) as mock_get_geo:
        rec = fetch_geo_series("GSE207998", tmp_path)
    assert rec.accession == "GSE207998"
    mock_get_geo.assert_called_once()
    assert "filepath" in mock_get_geo.call_args.kwargs

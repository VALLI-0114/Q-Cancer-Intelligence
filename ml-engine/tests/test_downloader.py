"""Tests for downloader."""

from pathlib import Path
from unittest.mock import MagicMock, patch
from data_acquisition.downloader import download_file, _normalize_url


def test_normalize_url():
    assert _normalize_url("ftp://ftp.ncbi.nlm.nih.gov/geo/test.gz") == "https://ftp.ncbi.nlm.nih.gov/geo/test.gz"


def test_download_skip_existing(tmp_path: Path):
    dest = tmp_path / "sample.txt"
    dest.write_text("hello", encoding="utf-8")
    from data_acquisition.utils import compute_sha256
    h = compute_sha256(dest)
    res = download_file("https://example.org/sample.txt", dest, expected_sha256=h)
    assert res.status == "SKIPPED_EXISTS"
    assert res.sha256 == h


def test_https_download_and_size_mismatch(tmp_path: Path):
    dest = tmp_path / "data.txt"
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.headers = {"Content-Length": "100"}
    mock_resp.iter_content.return_value = [b"short"]
    mock_resp.__enter__ = MagicMock(return_value=mock_resp)
    mock_resp.__exit__ = MagicMock(return_value=False)

    with patch("data_acquisition.downloader.requests.get", return_value=mock_resp):
        res = download_file("https://example.org/data.txt", dest, max_retries=1, rate_limit_delay=0)
    assert res.status == "FAILED"
    assert "Size mismatch" in res.error


def test_resume_partial_download(tmp_path: Path):
    dest = tmp_path / "resume.txt"
    part = tmp_path / "resume.txt.part"
    part.write_bytes(b"abc")

    mock_resp = MagicMock()
    mock_resp.status_code = 206
    mock_resp.headers = {"Content-Length": "3"}
    mock_resp.iter_content.return_value = [b"def"]
    mock_resp.__enter__ = MagicMock(return_value=mock_resp)
    mock_resp.__exit__ = MagicMock(return_value=False)

    with patch("data_acquisition.downloader.requests.get", return_value=mock_resp):
        res = download_file("https://example.org/resume.txt", dest, max_retries=1, rate_limit_delay=0)
    assert res.status == "DOWNLOADED"
    assert dest.read_bytes() == b"abcdef"


def test_invalid_http_response_recovery(tmp_path: Path):
    dest = tmp_path / "bad.txt"
    bad_resp = MagicMock()
    bad_resp.status_code = 500
    bad_resp.raise_for_status.side_effect = Exception("500 Server Error")
    bad_resp.__enter__ = MagicMock(return_value=bad_resp)
    bad_resp.__exit__ = MagicMock(return_value=False)

    with patch("data_acquisition.downloader.requests.get", return_value=bad_resp):
        try:
            download_file("https://example.org/bad.txt", dest, max_retries=1, rate_limit_delay=0)
        except Exception:
            pass
    assert not dest.exists()

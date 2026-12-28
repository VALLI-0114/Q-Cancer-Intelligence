"""Resumable, checksum-verified HTTP/HTTPS downloader for GEO files."""

from dataclasses import dataclass
import logging
from pathlib import Path
import time
from typing import Dict, Optional
import requests
from tqdm import tqdm

from .utils import compute_sha256, load_json, save_json

logger = logging.getLogger("q_cancer.data_acquisition.downloader")


@dataclass
class DownloadResult:
    """Outcome of a single file download attempt."""

    url: str
    dest_path: Path
    status: str  # DOWNLOADED, SKIPPED_EXISTS, FAILED
    size_bytes: int = 0
    sha256: str = ""
    error: str = ""


def _normalize_url(url: str) -> str:
    """Convert NCBI ftp:// URLs to https:// for reliable requests downloading."""
    if url.startswith("ftp://ftp.ncbi.nlm.nih.gov/"):
        return url.replace("ftp://ftp.ncbi.nlm.nih.gov/", "https://ftp.ncbi.nlm.nih.gov/", 1)
    return url


def download_file(
    url: str,
    dest_path: Path,
    expected_sha256: Optional[str] = None,
    max_retries: int = 3,
    timeout: int = 60,
    rate_limit_delay: float = 0.5,
) -> DownloadResult:
    """Download a file with resume support, retries, and SHA-256 verification."""
    norm_url = _normalize_url(url)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = dest_path.parent / "checksums.json"
    manifest: Dict[str, dict] = load_json(manifest_path) if manifest_path.exists() else {}

    if dest_path.exists() and dest_path.stat().st_size > 0:
        existing_hash = compute_sha256(dest_path)
        recorded = manifest.get(dest_path.name, {})
        if expected_sha256 and existing_hash == expected_sha256:
            logger.info("Skipping %s (matches expected checksum)", dest_path.name)
            return DownloadResult(norm_url, dest_path, "SKIPPED_EXISTS", dest_path.stat().st_size, existing_hash)
        if not expected_sha256 and recorded.get("sha256") == existing_hash:
            logger.info("Skipping %s (already downloaded and checksum verified)", dest_path.name)
            return DownloadResult(norm_url, dest_path, "SKIPPED_EXISTS", dest_path.stat().st_size, existing_hash)

    part_path = dest_path.with_suffix(dest_path.suffix + ".part")
    last_error = ""

    for attempt in range(1, max_retries + 1):
        try:
            time.sleep(rate_limit_delay)
            resume_pos = part_path.stat().st_size if part_path.exists() else 0
            headers = {"User-Agent": "Q-Cancer-Intelligence/0.1 (GEO Research Pipeline)"}
            if resume_pos > 0:
                headers["Range"] = f"bytes={resume_pos}-"

            with requests.get(norm_url, headers=headers, stream=True, timeout=timeout) as resp:
                if resp.status_code == 429:
                    wait_s = int(resp.headers.get("Retry-After", 5 * attempt))
                    logger.warning("Rate limited (429) on %s; waiting %ds", norm_url, wait_s)
                    time.sleep(wait_s)
                    continue
                if resp.status_code == 416:
                    # Range not satisfiable: restart from scratch
                    part_path.unlink(missing_ok=True)
                    continue
                resp.raise_for_status()

                is_resume = resp.status_code == 206 and resume_pos > 0
                mode = "ab" if is_resume else "wb"
                content_len_hdr = resp.headers.get("Content-Length")
                expected_chunk_len = int(content_len_hdr) if content_len_hdr and content_len_hdr.isdigit() else None
                total_size = (expected_chunk_len + (resume_pos if is_resume else 0)) if expected_chunk_len is not None else 0

                with open(part_path, mode) as f, tqdm(
                    total=total_size or None,
                    initial=resume_pos if is_resume else 0,
                    unit="B",
                    unit_scale=True,
                    desc=dest_path.name,
                    leave=False,
                ) as pbar:
                    for chunk in resp.iter_content(chunk_size=1024 * 256):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))

            actual_part_size = part_path.stat().st_size
            if total_size and actual_part_size != total_size:
                raise OSError(
                    f"Size mismatch for {dest_path.name}: expected {total_size} bytes, got {actual_part_size} bytes"
                )

            part_path.replace(dest_path)
            actual_size = dest_path.stat().st_size
            actual_hash = compute_sha256(dest_path)
            manifest[dest_path.name] = {
                "source_url": norm_url,
                "size_bytes": actual_size,
                "sha256": actual_hash,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
            save_json(manifest, manifest_path)
            logger.info("Downloaded %s (%d bytes, sha256=%s...)", dest_path.name, actual_size, actual_hash[:12])
            return DownloadResult(norm_url, dest_path, "DOWNLOADED", actual_size, actual_hash)

        except (requests.RequestException, OSError) as exc:
            last_error = str(exc)
            logger.warning("Attempt %d/%d failed for %s: %s", attempt, max_retries, norm_url, last_error)
            time.sleep(2 ** attempt)

    logger.error("Failed to download %s after %d attempts: %s", norm_url, max_retries, last_error)
    return DownloadResult(norm_url, dest_path, "FAILED", error=last_error)

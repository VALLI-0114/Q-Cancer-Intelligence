"""Individual JSON quality reports and combined HTML validation report."""

import html
import logging
from pathlib import Path
from typing import Any, Dict, List

from .utils import format_bytes, save_json

logger = logging.getLogger("q_cancer.data_acquisition.report_generator")


def save_individual_quality_report(report: Dict[str, Any], validation_dir: Path) -> Path:
    """Save {accession}_quality_report.json."""
    acc = report["geo_accession"]
    out_path = validation_dir / f"{acc}_quality_report.json"
    save_json(report, out_path)
    logger.info("Saved quality report: %s", out_path)
    return out_path


def generate_html_report(
    reports: List[Dict[str, Any]],
    inventory_entries: List[Dict[str, Any]],
    output_html: Path,
) -> Path:
    """Generate complete_dataset_validation_report.html with summary cards and bar charts."""
    output_html.parent.mkdir(parents=True, exist_ok=True)

    rows_html = []
    for entry in inventory_entries:
        acc = html.escape(str(entry["geo_accession"]))
        suit = html.escape(str(entry["research_suitability"]))
        cancer_n = entry["verified_cancer_sample_count"]
        ctrl_n = entry["verified_healthy_control_count"]
        unk_n = entry["unknown_sample_count"]
        total = max(1, cancer_n + ctrl_n + unk_n)
        c_pct = round(100 * cancer_n / total, 1)
        h_pct = round(100 * ctrl_n / total, 1)
        u_pct = round(100 * unk_n / total, 1)

        rows_html.append(
            f"<tr>"
            f"<td><strong>{acc}</strong></td>"
            f"<td>{html.escape(str(entry['cancer_category']))}</td>"
            f"<td>{entry['total_geo_samples']}</td>"
            f"<td>{entry['downloaded_file_count']} ({html.escape(str(entry['total_downloaded_size_human']))})</td>"
            f"<td>{html.escape(str(entry['validation_status']))}</td>"
            f"<td><code>{suit}</code></td>"
            f"<td>"
            f"<div style='display:flex;width:180px;height:14px;background:#eee;border-radius:3px;overflow:hidden;'>"
            f"<div style='width:{c_pct}%;background:#d9534f;' title='Cancer: {cancer_n}'></div>"
            f"<div style='width:{h_pct}%;background:#5cb85c;' title='Healthy: {ctrl_n}'></div>"
            f"<div style='width:{u_pct}%;background:#f0ad4e;' title='Unverified: {unk_n}'></div>"
            f"</div>"
            f"<small>C:{cancer_n} H:{ctrl_n} U:{unk_n}</small>"
            f"</td>"
            f"</tr>"
        )

    detail_sections = []
    for rep in reports:
        acc = html.escape(str(rep["geo_accession"]))
        warns = "".join(f"<li>{html.escape(w)}</li>" for w in rep.get("warnings", [])) or "<li>None</li>"
        total_bytes = sum(f.get("size_bytes", 0) for f in rep.get("file_integrity", []))
        detail_sections.append(
            f"<section style='border:1px solid #ddd;padding:14px;margin:14px 0;border-radius:6px;'>"
            f"<h3>{acc} &mdash; {html.escape(rep.get('research_suitability', ''))}</h3>"
            f"<p><strong>Validation:</strong> {html.escape(rep.get('validation_status', ''))} | "
            f"<strong>Total Size:</strong> {format_bytes(total_bytes)} | "
            f"<strong>Samples:</strong> {rep.get('metadata_quality', {}).get('total_samples', 0)}</p>"
            f"<p><strong>Warnings:</strong></p><ul>{warns}</ul>"
            f"</section>"
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Q-Cancer Intelligence - Stage 01 Dataset Validation Report</title>
  <style>
    body {{ font-family: Segoe UI, Arial, sans-serif; margin: 28px; color: #222; }}
    table {{ border-collapse: collapse; width: 100%; margin-top: 16px; }}
    th, td {{ border: 1px solid #ccc; padding: 8px 10px; text-align: left; }}
    th {{ background: #f4f6f8; }}
    code {{ background: #f1f1f1; padding: 2px 5px; border-radius: 3px; }}
  </style>
</head>
<body>
  <h1>Q-Cancer Intelligence &mdash; Stage 01 Dataset Validation Report</h1>
  <p>Automated GEO Dataset Acquisition, Metadata Extraction &amp; Data-Quality Validation.</p>
  <table>
    <thead>
      <tr>
        <th>Accession</th><th>Category</th><th>Samples</th><th>Downloaded</th>
        <th>Validation</th><th>Research Suitability</th><th>Label Distribution</th>
      </tr>
    </thead>
    <tbody>
      {''.join(rows_html)}
    </tbody>
  </table>
  <h2>Dataset Details &amp; Warnings</h2>
  {''.join(detail_sections)}
</body>
</html>
"""
    output_html.write_text(html_doc, encoding="utf-8")
    logger.info("Generated HTML validation report: %s", output_html)
    return output_html

"""Tests for the headless EDA report, findings and plots."""

import json
import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from eda import run_eda  # noqa: E402


def test_run_eda_generates_report_findings_and_plots(tmp_path):
    rows = []
    for index, (year, v_rel) in enumerate([(2024, 5.0), (2024, 10.0), (2025, 15.0), (2025, 40.0)]):
        rows.append(
            {
                "des": f"202{year % 10} AA{index}",
                "orbit_id": index + 1,
                "jd": 2460000.5 + index,
                "cd": f"{year}-06-0{index + 1} 12:00:00",
                "dist": 0.01 + index * 0.005,
                "dist_min": 0.009 + index * 0.005,
                "dist_max": 0.011 + index * 0.005,
                "v_rel": v_rel,
                "v_inf": v_rel - 0.1,
                "t_sigma_f": "0",
                "h": 22.0,
                "diameter": None,
                "diameter_sigma": None,
                "fullname": f"(202{year % 10} AA{index})",
            }
        )
    db_path = tmp_path / "cosmicwatch.db"
    with sqlite3.connect(db_path) as connection:
        pd.DataFrame(rows).to_sql("asteroid_approaches", connection, index=False)

    processed_dir = tmp_path / "processed"
    plots_dir = tmp_path / "visualizations"
    report = run_eda(db_path, processed_dir, plots_dir)

    assert report["summary"]["total_records"] == 4
    assert report["yearly"]["2024"]["dist_count"] == 2
    assert report["summary"]["missing_diameter"] == 4

    report_file = json.loads((processed_dir / "analysis_report.json").read_text(encoding="utf-8"))
    assert report_file["summary"]["total_records"] == 4

    findings = (processed_dir / "eda_findings.txt").read_text(encoding="utf-8")
    assert "Total close approaches: 4" in findings
    assert "Missing diameters" in findings

    expected_plots = {
        "distance_distribution.png",
        "velocity_distribution.png",
        "yearly_approaches.png",
        "yearly_velocity.png",
        "distance_vs_velocity.png",
        "correlation_heatmap.png",
        "velocity_boxplot.png",
    }
    assert {path.name for path in plots_dir.glob("*.png")} == expected_plots
    assert all(path.stat().st_size > 0 for path in plots_dir.glob("*.png"))

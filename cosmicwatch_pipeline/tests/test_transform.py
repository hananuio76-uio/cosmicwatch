"""Tests for the pandas + Pydantic transformation stage."""

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from transform import clean_data, load_raw, run_transform, validate_data  # noqa: E402

FIELDS = [
    "des",
    "orbit_id",
    "jd",
    "cd",
    "dist",
    "dist_min",
    "dist_max",
    "v_rel",
    "v_inf",
    "t_sigma_f",
    "h",
    "diameter",
    "diameter_sigma",
    "fullname",
]


def make_row(**overrides):
    row = {
        "des": "2025 AB",
        "orbit_id": "1",
        "jd": "2460000.5",
        "cd": "2025-Jan-15 12:30",
        "dist": "0.025",
        "dist_min": "0.020",
        "dist_max": "0.030",
        "v_rel": "12.5",
        "v_inf": "11.2",
        "t_sigma_f": "0",
        "h": "22.5",
        "diameter": None,
        "diameter_sigma": None,
        "fullname": "     (2025 AB)     ",
    }
    row.update(overrides)
    return row


def write_raw(tmp_path: Path, rows: list[dict]) -> Path:
    raw_file = tmp_path / "asteroids_raw.json"
    raw_file.write_text(
        json.dumps(
            {
                "signature": "1.5",
                "count": len(rows),
                "fields": FIELDS,
                "data": [[row[field] for field in FIELDS] for row in rows],
            }
        ),
        encoding="utf-8",
    )
    return raw_file


def test_clean_data_drops_invalid_rows_and_nulls_optional_values(tmp_path):
    rows = [
        make_row(),
        make_row(),  # exact duplicate
        make_row(des="   "),
        make_row(dist="-0.01"),
        make_row(
            dist="0.05",
            dist_min="0.06",
            dist_max="0.04",
            v_inf="-1",
            h="-2",
            diameter="0",
            diameter_sigma="-3",
        ),
    ]
    df = clean_data(load_raw(write_raw(tmp_path, rows)))

    assert len(df) == 2
    bad_optional = df.loc[df["dist"] == 0.05].iloc[0]
    for column in ("dist_min", "dist_max", "v_inf", "h", "diameter", "diameter_sigma"):
        assert pd.isna(bad_optional[column])


def test_run_transform_strips_whitespace_and_writes_csv(tmp_path):
    rows = [make_row(), make_row(des="2025 CD", diameter="0.5", diameter_sigma="0.1")]
    raw_file = write_raw(tmp_path, rows)
    output_file = tmp_path / "asteroids_clean.csv"

    df = run_transform(raw_file, output_file)

    assert len(df) == 2
    assert df["fullname"].iloc[0] == "(2025 AB)"
    assert pd.isna(df["diameter"].iloc[0])
    assert df["diameter"].iloc[1] == 0.5
    assert output_file.exists()
    written = pd.read_csv(output_file)
    assert list(written.columns) == FIELDS
    assert len(written) == 2


def test_validate_data_reports_invalid_record():
    df = pd.DataFrame(
        [
            {
                "des": "2025 AB",
                "orbit_id": 1,
                "jd": 2460000.5,
                "cd": pd.Timestamp("2025-01-15 12:30"),
                "dist": 0.025,
                "dist_min": None,
                "dist_max": None,
                "v_rel": 12.5,
                "v_inf": None,
                "t_sigma_f": "0",
                "h": None,
                "diameter": None,
                "diameter_sigma": None,
                "fullname": "   (2025 AB)   ",
            },
            {
                "des": "2025 AB",
                "orbit_id": 1,
                "jd": 2460000.5,
                "cd": pd.Timestamp("2025-01-15 12:30"),
                "dist": -1.0,
                "dist_min": None,
                "dist_max": None,
                "v_rel": 12.5,
                "v_inf": None,
                "t_sigma_f": "0",
                "h": None,
                "diameter": None,
                "diameter_sigma": None,
                "fullname": "(2025 AB)",
            },
        ]
    )
    validated, invalid = validate_data(df)
    assert invalid == 1
    assert validated["fullname"].tolist() == ["(2025 AB)"]

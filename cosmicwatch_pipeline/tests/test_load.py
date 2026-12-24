"""Tests for loading the cleaned CSV into SQLite."""

import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from load import load_dataframe  # noqa: E402

COLUMNS = [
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


def make_csv(tmp_path: Path, duplicate: bool = False) -> Path:
    rows = [
        {
            "des": "2025 AB",
            "orbit_id": 1,
            "jd": 2460000.5,
            "cd": "2025-01-15 12:30:00",
            "dist": 0.025,
            "dist_min": 0.02,
            "dist_max": 0.03,
            "v_rel": 12.5,
            "v_inf": 11.2,
            "t_sigma_f": "0",
            "h": 22.5,
            "diameter": None,
            "diameter_sigma": None,
            "fullname": "(2025 AB)",
        },
        {
            "des": "2025 CD",
            "orbit_id": 2,
            "jd": 2460001.5,
            "cd": "2025-01-16 12:30:00",
            "dist": 0.015,
            "dist_min": 0.01,
            "dist_max": 0.02,
            "v_rel": 8.5,
            "v_inf": 8.0,
            "t_sigma_f": "< 00:01",
            "h": 24.0,
            "diameter": 0.4,
            "diameter_sigma": 0.1,
            "fullname": "(2025 CD)",
        },
    ]
    if duplicate:
        rows.append(rows[0].copy())
    path = tmp_path / "asteroids_clean.csv"
    pd.DataFrame(rows, columns=COLUMNS).to_csv(path, index=False)
    return path


def test_load_dataframe_creates_table_and_index(tmp_path):
    csv_path = make_csv(tmp_path)
    db_path = tmp_path / "cosmicwatch.db"

    assert load_dataframe(csv_path, db_path) == 2

    with sqlite3.connect(db_path) as connection:
        count = connection.execute("SELECT COUNT(*) FROM asteroid_approaches").fetchone()[0]
        index = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type='index' AND name='idx_asteroid_cd'"
        ).fetchone()
        first = connection.execute(
            "SELECT des, fullname, diameter FROM asteroid_approaches ORDER BY cd LIMIT 1"
        ).fetchone()
    assert count == 2
    assert index is not None
    assert first == ("2025 AB", "(2025 AB)", None)


def test_load_dataframe_rejects_duplicates(tmp_path):
    csv_path = make_csv(tmp_path, duplicate=True)
    with pytest.raises(ValueError, match="DATABASE VERIFICATION FAILED"):
        load_dataframe(csv_path, tmp_path / "cosmicwatch.db")

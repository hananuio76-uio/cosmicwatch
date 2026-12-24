"""Tests for EDA statistics helpers."""

import math
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from stats_engine import get_basic_stats, get_outliers, get_yearly_analysis  # noqa: E402


def sample_df():
    return pd.DataFrame(
        {
            "des": ["A", "B", "C", "D", "E"],
            "year": [2024, 2024, 2025, 2025, 2025],
            "dist": [0.01, 0.02, 0.03, 0.04, 0.05],
            "v_rel": [5.0, 6.0, 7.0, 8.0, 100.0],
            "diameter": [None, 0.5, None, None, None],
        }
    )


def test_basic_stats_are_native_and_complete():
    stats = get_basic_stats(sample_df())
    assert stats["total_records"] == 5
    assert math.isclose(stats["mean_dist"], 0.03)
    assert math.isclose(stats["median_dist"], 0.03)
    assert math.isclose(stats["mean_v_rel"], 25.2)
    assert stats["measured_diameter"] == 1
    assert stats["missing_diameter"] == 4
    assert isinstance(stats["pearson_dist_v_rel"], float)


def test_outliers_and_yearly_analysis():
    df = sample_df()
    outliers = get_outliers(df, "v_rel")
    assert outliers["count"] == 1
    assert outliers["outlier_ids"] == ["E"]

    yearly = get_yearly_analysis(df)
    assert yearly["2024"]["dist_count"] == 2
    assert yearly["2025"]["dist_count"] == 3
    assert math.isclose(yearly["2024"]["v_rel_mean"], 5.5)
    assert isinstance(yearly["2024"]["dist_count"], int)

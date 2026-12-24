from typing import Any

import pandas as pd


def get_basic_stats(df: pd.DataFrame) -> dict[str, Any]:
    """Return descriptive statistics as JSON-serializable native values."""
    dist = df["dist"]
    v_rel = df["v_rel"]
    return {
        "total_records": int(len(df)),
        "mean_dist": float(dist.mean()),
        "median_dist": float(dist.median()),
        "std_dist": float(dist.std()),
        "min_dist": float(dist.min()),
        "max_dist": float(dist.max()),
        "mean_v_rel": float(v_rel.mean()),
        "median_v_rel": float(v_rel.median()),
        "std_v_rel": float(v_rel.std()),
        "max_v_rel": float(v_rel.max()),
        "pearson_dist_v_rel": float(dist.corr(v_rel)),
        "measured_diameter": int(df["diameter"].notna().sum()),
        "missing_diameter": int(df["diameter"].isna().sum()),
    }


def get_outliers(df: pd.DataFrame, column: str) -> dict[str, Any]:
    """Return IQR outlier bounds, count and designations for a column."""
    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
    return {
        "column": column,
        "lower_bound": float(lower_bound),
        "upper_bound": float(upper_bound),
        "count": int(len(outliers)),
        "outlier_ids": [str(value) for value in outliers["des"].tolist()],
    }


def get_yearly_analysis(df: pd.DataFrame) -> dict[str, dict[str, float | int]]:
    """Aggregate close-approach count, mean distance and mean velocity by year."""
    yearly = df.groupby("year").agg(
        {
            "dist": ["mean", "count"],
            "v_rel": "mean",
        }
    )
    yearly.columns = ["_".join(col).strip() for col in yearly.columns]
    result: dict[str, dict[str, float | int]] = {}
    for year, row in yearly.iterrows():
        result[str(int(year))] = {
            "dist_mean": float(row["dist_mean"]),
            "dist_count": int(row["dist_count"]),
            "v_rel_mean": float(row["v_rel_mean"]),
        }
    return result

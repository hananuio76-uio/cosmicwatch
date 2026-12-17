import pandas as pd
import numpy as np

def get_basic_stats(df: pd.DataFrame):
    return {
        "total_records": len(df),
        "mean_dist": df["dist"].mean(),
        "min_dist": df["dist"].min(),
        "max_dist": df["dist"].max(),
        "mean_v_rel": df["v_rel"].mean(),
        "max_v_rel": df["v_rel"].max(),
    }

def get_outliers(df: pd.DataFrame, column: str):
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
    return {
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "count": len(outliers),
        "outlier_ids": outliers["des"].tolist()
    }

def get_yearly_analysis(df: pd.DataFrame):
    yearly = df.groupby("year").agg({
        "dist": ["mean", "count"],
        "v_rel": "mean"
    })
    # Flatten the MultiIndex columns to be JSON serializable
    yearly.columns = ['_'.join(col).strip() for col in yearly.columns.values]
    return yearly.to_dict()

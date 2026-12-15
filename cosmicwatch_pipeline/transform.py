
import json
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from logging_config import get_logger
from validation import AsteroidRecord

logger = get_logger(__name__)


BASE_DIR = Path(__file__).resolve().parent

input_file = BASE_DIR / "data" / "raw" / "asteroids_raw.json"

with open(input_file, "r", encoding="utf-8") as file:
    data = json.load(file)

logger.info("Raw records loaded: %d", len(data["data"]))

df = pd.DataFrame(data["data"], columns=data["fields"])

numeric_columns = [
    "orbit_id",
    "jd",
    "dist",
    "dist_min",
    "dist_max",
    "v_rel",
    "v_inf",
    "h",
    "diameter",
    "diameter_sigma"
]

for column in numeric_columns:
    if column in df.columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

df["cd"] = pd.to_datetime(
    df["cd"],
    format="%Y-%b-%d %H:%M",
    errors="coerce"
)

df = df.drop_duplicates().reset_index(drop=True)

logger.info("Records after duplicate removal: %d", len(df))

logger.info("Records with available diameter:")
logger.info(
    df.loc[
        df["diameter"].notna(),
        ["des", "cd", "diameter", "diameter_sigma", "h"]
    ].to_string()
)

logger.info("Diameter data types:")
logger.info(df[["diameter", "diameter_sigma"]].dtypes.to_string())

invalid_des = (
    df["des"].isna()
    | (df["des"].astype("string").str.strip() == "")
)

invalid_dates = (
    df["cd"].isna()
    | ~df["cd"].between(
        pd.Timestamp("2024-01-01"),
        pd.Timestamp("2025-12-31 23:59:59")
    )
)

invalid_dist = df["dist"].isna() | (df["dist"] <= 0)

invalid_v_rel = df["v_rel"].isna() | (df["v_rel"] <= 0)

invalid_v_inf = df["v_inf"].notna() & (df["v_inf"] <= 0)

invalid_h = df["h"].notna() & (df["h"] <= 0)

invalid_distance_range = (
    (df["dist_min"].notna() & (df["dist_min"] <= 0))
    | (df["dist_max"].notna() & (df["dist_max"] <= 0))
    | (df["dist_min"].notna() & (df["dist_min"] > df["dist"]))
    | (df["dist_max"].notna() & (df["dist"] > df["dist_max"]))
)

invalid_diameter = (
    df["diameter"].notna()
    & (df["diameter"] <= 0)
)

logger.info("========== DATA VALIDATION REPORT ==========")
logger.info("Invalid asteroid designations: %d", invalid_des.sum())
logger.info("Invalid dates: %d", invalid_dates.sum())
logger.info("Invalid distances: %d", invalid_dist.sum())
logger.info("Invalid relative velocities: %d", invalid_v_rel.sum())
logger.info("Invalid velocities at infinity: %d", invalid_v_inf.sum())
logger.info("Invalid absolute magnitudes: %d", invalid_h.sum())
logger.info("Invalid distance ranges: %d", invalid_distance_range.sum())
logger.info("Invalid available diameters: %d", invalid_diameter.sum())

original_records = len(df)

invalid_essential = (
    invalid_des
    | invalid_dates
    | invalid_dist
    | invalid_v_rel
)

df = df.loc[~invalid_essential].copy()

df.loc[df["v_inf"] <= 0, "v_inf"] = float("nan")
df.loc[df["h"] <= 0, "h"] = float("nan")
df.loc[df["diameter"] <= 0, "diameter"] = float("nan")
df.loc[df["diameter_sigma"] <= 0, "diameter_sigma"] = float("nan")

df.loc[
    df["dist_min"].notna() & (df["dist_min"] <= 0),
    "dist_min"
] = float("nan")

df.loc[
    df["dist_min"].notna() & (df["dist_min"] > df["dist"]),
    "dist_min"
] = float("nan")

df.loc[
    df["dist_max"].notna() & (df["dist_max"] <= 0),
    "dist_max"
] = float("nan")

df.loc[
    df["dist_max"].notna() & (df["dist"] > df["dist_max"]),
    "dist_max"
] = float("nan")

df = df.reset_index(drop=True)

logger.info("========== CLEANING SUMMARY ==========")
logger.info("Original records: %d", original_records)
logger.info("Removed invalid essential records: %d", original_records - len(df))
logger.info("Remaining records before Pydantic: %d", len(df))

valid_records = []
invalid_records = 0

for record in df.to_dict(orient="records"):

    cleaned_record = {}

    for key, value in record.items():
        if pd.isna(value):
            cleaned_record[key] = None
        else:
            cleaned_record[key] = value

    try:
        asteroid = AsteroidRecord.model_validate(cleaned_record)
        valid_records.append(asteroid.model_dump())

    except ValidationError:
        invalid_records += 1

df = pd.DataFrame(valid_records)

logger.info("========== PYDANTIC VALIDATION REPORT ==========")
logger.info("Records checked: %d", len(valid_records) + invalid_records)
logger.info("Valid records: %d", len(valid_records))
logger.info("Invalid records: %d", invalid_records)

logger.info("========== CLEANED DATASET INFORMATION ==========")
logger.info(df.info().__str__() if hasattr(df.info(), '__str__') else df.info())

logger.info("Missing values:")
logger.info(df.isnull().sum().to_string())

logger.info("Dataset dimensions:")
logger.info("Shape: %s", str(df.shape))

logger.info("Statistical summary:")
logger.info(df.describe().to_string())

output_dir = BASE_DIR / "data" / "processed"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "asteroids_clean.csv"

df.to_csv(output_file, index=False)

logger.info("========== TRANSFORMATION SUMMARY ==========")
logger.info("Processed records: %d", len(df))
logger.info("Processed columns: %d", len(df.columns))
logger.info("Saved file: %s", output_file)
logger.info("Transformation completed!")

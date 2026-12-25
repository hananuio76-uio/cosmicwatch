import io
import json
from pathlib import Path
from typing import Any

import pandas as pd
from pydantic import ValidationError

from logging_config import get_logger
from validation import AsteroidRecord

logger = get_logger(__name__)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = BASE_DIR / "data" / "raw" / "asteroids_raw.json"
DEFAULT_OUTPUT = BASE_DIR / "data" / "processed" / "asteroids_clean.csv"

NUMERIC_COLUMNS = [
    "orbit_id",
    "jd",
    "dist",
    "dist_min",
    "dist_max",
    "v_rel",
    "v_inf",
    "h",
    "diameter",
    "diameter_sigma",
]


def load_raw(input_file: Path = DEFAULT_INPUT) -> pd.DataFrame:
    """Load the raw API JSON payload into a DataFrame."""
    with open(input_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    fields = data.get("fields")
    rows = data.get("data")
    if not isinstance(fields, list) or not isinstance(rows, list):
        raise ValueError(f"Malformed raw dataset in {input_file}")

    logger.info("Raw records loaded: %d", len(rows))
    return pd.DataFrame(rows, columns=fields)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Coerce types, remove duplicates and clean invalid values with pandas."""
    df = df.copy()

    for column in NUMERIC_COLUMNS:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")

    df["cd"] = pd.to_datetime(
        df["cd"],
        format="%Y-%b-%d %H:%M",
        errors="coerce",
    )

    df = df.drop_duplicates().reset_index(drop=True)
    logger.info("Records after duplicate removal: %d", len(df))

    logger.info("Records with available diameter:")
    logger.info(
        df.loc[
            df["diameter"].notna(),
            ["des", "cd", "diameter", "diameter_sigma", "h"],
        ].to_string()
    )
    logger.info("Diameter data types:")
    logger.info(df[["diameter", "diameter_sigma"]].dtypes.to_string())

    invalid_des = df["des"].isna() | (df["des"].astype("string").str.strip() == "")
    invalid_dates = df["cd"].isna() | ~df["cd"].between(
        pd.Timestamp("2024-01-01"),
        pd.Timestamp("2025-12-31 23:59:59"),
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
    invalid_diameter = df["diameter"].notna() & (df["diameter"] <= 0)

    logger.info("========== DATA VALIDATION REPORT ==========")
    logger.info("Invalid asteroid designations: %d", int(invalid_des.sum()))
    logger.info("Invalid dates: %d", int(invalid_dates.sum()))
    logger.info("Invalid distances: %d", int(invalid_dist.sum()))
    logger.info("Invalid relative velocities: %d", int(invalid_v_rel.sum()))
    logger.info("Invalid velocities at infinity: %d", int(invalid_v_inf.sum()))
    logger.info("Invalid absolute magnitudes: %d", int(invalid_h.sum()))
    logger.info("Invalid distance ranges: %d", int(invalid_distance_range.sum()))
    logger.info("Invalid available diameters: %d", int(invalid_diameter.sum()))

    original_records = len(df)
    invalid_essential = invalid_des | invalid_dates | invalid_dist | invalid_v_rel
    df = df.loc[~invalid_essential].copy().reset_index(drop=True)

    # Optional values that are impossible become missing; missing never means zero.
    for column in ("v_inf", "h", "diameter", "diameter_sigma"):
        df.loc[df[column].notna() & (df[column] <= 0), column] = float("nan")

    df.loc[
        df["dist_min"].notna()
        & ((df["dist_min"] <= 0) | (df["dist_min"] > df["dist"])),
        "dist_min",
    ] = float("nan")
    df.loc[
        df["dist_max"].notna()
        & ((df["dist_max"] <= 0) | (df["dist"] > df["dist_max"])),
        "dist_max",
    ] = float("nan")

    logger.info("========== CLEANING SUMMARY ==========")
    logger.info("Original records: %d", original_records)
    logger.info("Removed invalid essential records: %d", original_records - len(df))
    logger.info("Remaining records before Pydantic: %d", len(df))
    return df


def validate_data(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Validate each cleaned row through the Pydantic model."""
    valid_records: list[dict[str, Any]] = []
    invalid_records = 0

    for record in df.to_dict(orient="records"):
        cleaned_record = {
            key: (None if pd.isna(value) else value)
            for key, value in record.items()
        }
        try:
            asteroid = AsteroidRecord.model_validate(cleaned_record)
            valid_records.append(asteroid.model_dump())

        except ValidationError as exc:
            invalid_records += 1

            logger.warning(
                "Rejected asteroid record: %s",
                cleaned_record
            )

            logger.warning(
                "Validation errors: %s",
                exc.errors()
            )

    validated = pd.DataFrame(
        valid_records,
        columns=list(AsteroidRecord.model_fields),
    )
    return validated, invalid_records


def run_transform(
    input_file: Path = DEFAULT_INPUT,
    output_file: Path = DEFAULT_OUTPUT,
) -> pd.DataFrame:
    """Run the full pandas + Pydantic transformation and write the clean CSV."""
    raw_df = load_raw(input_file)
    cleaned_df = clean_data(raw_df)
    df, invalid_records = validate_data(cleaned_df)

    logger.info("========== PYDANTIC VALIDATION REPORT ==========")
    logger.info("Records checked: %d", len(df) + invalid_records)
    logger.info("Valid records: %d", len(df))
    logger.info("Invalid records: %d", invalid_records)

    logger.info("========== CLEANED DATASET INFORMATION ==========")
    info_buffer = io.StringIO()
    df.info(buf=info_buffer)
    logger.info("Dataset information:\n%s", info_buffer.getvalue())

    logger.info("Missing values:")
    logger.info(df.isnull().sum().to_string())
    logger.info("Dataset dimensions:")
    logger.info("Shape: %s", str(df.shape))
    logger.info("Statistical summary:")
    logger.info(df.describe().to_string())

    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)

    logger.info("========== TRANSFORMATION SUMMARY ==========")
    logger.info("Processed records: %d", len(df))
    logger.info("Processed columns: %d", len(df.columns))
    logger.info("Saved file: %s", output_file)
    logger.info("Transformation completed!")
    return df


def main() -> None:
    run_transform()


if __name__ == "__main__":
    main()

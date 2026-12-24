import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

PIPELINE_DIR = Path(__file__).resolve().parents[2]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from validation import AsteroidRecord  # noqa: E402

DEFAULT_INPUT = Path(__file__).resolve().parent / "asteroids_raw.json"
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


def verify_raw(input_file: Path = DEFAULT_INPUT) -> None:
    """Validate raw API JSON structure and records, raising on any failure."""
    with open(input_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    fields = data["fields"]
    rows = data["data"]
    record_lengths = {len(row) for row in rows}

    df = pd.DataFrame(rows, columns=fields)
    df["cd"] = pd.to_datetime(df["cd"], format="%Y-%b-%d %H:%M", errors="coerce")

    valid_records = 0
    invalid_records = 0
    for row in rows:
        record: dict[str, Any] = dict(zip(fields, row))
        record = {key: (None if value == "" else value) for key, value in record.items()}
        try:
            for column in NUMERIC_COLUMNS:
                if record.get(column) is not None:
                    record[column] = float(record[column])
            if record.get("orbit_id") is not None:
                record["orbit_id"] = int(record["orbit_id"])
            record["cd"] = dt.datetime.strptime(record["cd"], "%Y-%b-%d %H:%M")
            AsteroidRecord.model_validate(record)
            valid_records += 1
        except (ValueError, TypeError, KeyError):
            invalid_records += 1

    print("========== RAW DATA VERIFICATION ==========")
    print("Total records:", len(rows))
    print("API count:", data.get("count"))
    print("Number of fields:", len(fields))
    print("Field names:", fields)
    print("Record lengths:", record_lengths)
    print("First approach:", df["cd"].min())
    print("Last approach:", df["cd"].max())
    print("Duplicate rows:", int(df.duplicated().sum()))
    print("========== PYDANTIC VALIDATION ==========")
    print("Records checked:", valid_records + invalid_records)
    print("Valid records:", valid_records)
    print("Invalid records:", invalid_records)

    passed = (
        len(rows) == data.get("count")
        and record_lengths == {len(fields)}
        and df["cd"].notna().all()
        and df.duplicated().sum() == 0
        and invalid_records == 0
    )
    if not passed:
        raise ValueError("Raw data verification failed")
    print("All verification checks passed!")


def main() -> None:
    verify_raw()


if __name__ == "__main__":
    main()

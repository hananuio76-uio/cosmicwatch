import sqlite3
from pathlib import Path

import pandas as pd

from logging_config import get_logger

logger = get_logger(__name__)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = BASE_DIR / "data" / "processed" / "asteroids_clean.csv"
DEFAULT_DB = BASE_DIR / "data" / "database" / "cosmicwatch.db"


def load_dataframe(
    input_file: Path = DEFAULT_INPUT,
    db_path: Path = DEFAULT_DB,
) -> int:
    """Load the cleaned CSV into SQLite and verify the loaded table."""
    input_file = Path(input_file)
    db_path = Path(db_path)

    if not input_file.exists():
        raise FileNotFoundError(f"Processed CSV not found: {input_file}")

    df = pd.read_csv(input_file)
    df["cd"] = pd.to_datetime(df["cd"], errors="coerce")
    logger.info("Records loaded from CSV: %d", len(df))

    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as connection:
        df.to_sql(
            "asteroid_approaches",
            connection,
            if_exists="replace",
            index=False,
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_asteroid_cd "
            "ON asteroid_approaches (cd);"
        )

        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM asteroid_approaches")
        total_records = cursor.fetchone()[0]

        cursor.execute("PRAGMA table_info(asteroid_approaches)")
        column_names = [column[1] for column in cursor.fetchall()]

        cursor.execute(
            """
            SELECT COUNT(*) FROM (
                SELECT des, cd, dist, v_rel
                FROM asteroid_approaches
                GROUP BY des, cd, dist, v_rel
                HAVING COUNT(*) > 1
            )
            """
        )
        duplicate_groups = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM asteroid_approaches
            WHERE des IS NULL
               OR TRIM(des) = ''
               OR cd IS NULL
               OR dist IS NULL
               OR dist <= 0
               OR v_rel IS NULL
               OR v_rel <= 0
            """
        )
        missing_essential = cursor.fetchone()[0]

        cursor.execute(
            "SELECT 1 FROM sqlite_master "
            "WHERE type = 'index' AND name = 'idx_asteroid_cd'"
        )
        index_exists = cursor.fetchone() is not None

    records_match = len(df) == total_records
    columns_match = column_names == list(df.columns)
    no_duplicates = duplicate_groups == 0
    no_missing_essential = missing_essential == 0

    logger.info("----- DATABASE LOADING REPORT -----")
    logger.info("CSV records: %d", len(df))
    logger.info("Database records: %d", total_records)
    logger.info("Records match: %s", records_match)
    logger.info("Database columns: %d", len(column_names))
    logger.info("Columns match: %s", columns_match)
    logger.info("Duplicate groups: %d", duplicate_groups)
    logger.info("Missing or invalid essential values: %d", missing_essential)
    logger.info("CD index present: %s", index_exists)
    logger.info("Database location: %s", db_path)

    if (
        records_match
        and columns_match
        and no_duplicates
        and no_missing_essential
        and index_exists
    ):
        logger.info("DATABASE LOADING COMPLETED SUCCESSFULLY!")
    else:
        raise ValueError("DATABASE VERIFICATION FAILED!")

    return total_records


def main() -> None:
    load_dataframe()


if __name__ == "__main__":
    main()

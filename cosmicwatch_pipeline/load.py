
import sqlite3
from pathlib import Path

import pandas as pd

from logging_config import get_logger

logger = get_logger(__name__)


BASE_DIR = Path(__file__).resolve().parent

input_file = BASE_DIR / "data" / "processed" / "asteroids_clean.csv"

if not input_file.exists():
    raise FileNotFoundError(f"Processed CSV not found: {input_file}")

df = pd.read_csv(input_file)

df["cd"] = pd.to_datetime(df["cd"], errors="coerce")

logger.info("Records loaded from CSV: %d", len(df))

db_dir = BASE_DIR / "data" / "database"
db_dir.mkdir(parents=True, exist_ok=True)

db_path = db_dir / "cosmicwatch.db"

with sqlite3.connect(db_path) as connection:

    df.to_sql(
        "asteroid_approaches",
        connection,
        if_exists="replace",
        index=False
    )

    # Index for date-based dashboard queries
    connection.execute("CREATE INDEX IF NOT EXISTS idx_asteroid_cd ON asteroid_approaches (cd);")

    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM asteroid_approaches"
    )

    total_records = cursor.fetchone()[0]

    cursor.execute(
        "PRAGMA table_info(asteroid_approaches)"
    )

    columns = cursor.fetchall()
    column_names = [column[1] for column in columns]

    cursor.execute("""
        SELECT COUNT(*) FROM (
            SELECT des, cd, dist, v_rel
            FROM asteroid_approaches
            GROUP BY des, cd, dist, v_rel
            HAVING COUNT(*) > 1
        )
    """)

    duplicate_groups = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM asteroid_approaches
        WHERE des IS NULL
           OR TRIM(des) = ''
           OR cd IS NULL
           OR dist IS NULL
           OR dist <= 0
           OR v_rel IS NULL
           OR v_rel <= 0
    """)

    missing_essential = cursor.fetchone()[0]

records_match = len(df) == total_records
columns_match = column_names == list(df.columns)
no_duplicates = duplicate_groups == 0
no_missing_essential = missing_essential == 0

logger.info("----- DATABASE LOADING REPORT -----")

logger.info("CSV records: %d", len(df))
logger.info("Database records: %d", total_records)
logger.info("Records match: %s", records_match)

logger.info("Database columns: %d", len(column_names))
logger.info(column_names)
logger.info("Columns match: %s", columns_match)

logger.info("Duplicate groups: %d", duplicate_groups)
logger.info("Missing or invalid essential values: %d", missing_essential)

logger.info("Database location: %s", db_path)

if (
    records_match
    and columns_match
    and no_duplicates
    and no_missing_essential
):

    logger.info("DATABASE LOADING COMPLETED SUCCESSFULLY!")

else:

    raise ValueError("DATABASE VERIFICATION FAILED!")

import sqlite3
import json
from pathlib import Path
import pandas as pd
from stats_engine import get_basic_stats, get_outliers, get_yearly_analysis
from logging_config import get_logger

logger = get_logger(__name__)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "database" / "cosmicwatch.db"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")

with sqlite3.connect(DB_PATH) as connection:
    df = pd.read_sql_query("SELECT * FROM asteroid_approaches", connection)

if df.empty:
    raise ValueError("Database contains no records!")

df["cd"] = pd.to_datetime(df["cd"], errors="coerce")
df["year"] = df["cd"].dt.year

# Calculate stats
stats = get_basic_stats(df)
outliers = get_outliers(df, "v_rel")
yearly = get_yearly_analysis(df)

# Assemble report
report = {
    "summary": stats,
    "outliers": outliers,
    "yearly": yearly
}

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
with open(PROCESSED_DIR / "analysis_report.json", "w") as f:
    json.dump(report, f, indent=4)

logger.info("EDA report generated as JSON at %s", PROCESSED_DIR / "analysis_report.json")

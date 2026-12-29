#Docstring to represent purpose
"""Configuration management for the CosmicWatch pipeline.

All mutable parameters are read from environment variables with sensible
defaults, following the 12-factor app methodology.
"""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

# Load the repository-root .env file when present, regardless of the working
# directory from which a pipeline script is started.
REPO_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(REPO_ROOT / ".env")


class PipelineConfig:
    """Central configuration for the ETL pipeline.

    Environment variables are read at instantiation time so that tests can
    monkeypatch them before creating a config instance.
    """

    def __init__(self) -> None:
        # NASA/JPL SBDB Close-Approach Data API. The public CAD API is keyless;
        # NASA_API_KEY is optional and only sent when explicitly configured.
        self.api_base_url: str = os.getenv(
            "NASA_API_BASE_URL",
            "https://ssd-api.jpl.nasa.gov/cad.api",
        )
        self.api_key: Optional[str] = os.getenv("NASA_API_KEY", "").strip() or None
        self.api_date_min: str = os.getenv("NASA_API_DATE_MIN", "2024-01-01")
        self.api_date_max: str = os.getenv("NASA_API_DATE_MAX", "2025-12-31")
        self.api_limit: int = int(os.getenv("NASA_API_LIMIT", "1000"))
        self.api_body: str = os.getenv("NASA_API_BODY", "Earth")
        self.api_timeout: int = int(os.getenv("NASA_API_TIMEOUT", "30"))
        self.api_max_retries: int = int(os.getenv("NASA_API_MAX_RETRIES", "3"))
        self.api_retry_backoff: float = float(os.getenv("NASA_API_RETRY_BACKOFF", "2.0"))

        # Path
        self.base_dir: Path = Path(__file__).resolve().parent
        self.raw_dir: Path = self.base_dir / "data" / "raw"
        self.processed_dir: Path = self.base_dir / "data" / "processed"
        self.database_dir: Path = self.base_dir / "data" / "database"
        self.visualizations_dir: Path = self.base_dir / "data" / "visualizations"
        self.log_dir: Path = self.base_dir / "logs"
        self.db_path: Path = self.database_dir / "cosmicwatch.db"
        self.raw_file: Path = self.raw_dir / "asteroids_raw.json"
        self.clean_csv: Path = self.processed_dir / "asteroids_clean.csv"
        self.report_file: Path = self.processed_dir / "analysis_report.json"
        self.findings_file: Path = self.processed_dir / "eda_findings.txt"

        # Logging
        self.log_level: str = os.getenv("LOG_LEVEL", "INFO")


config = PipelineConfig()


import requests
import json
import logging
from pathlib import Path

from config import config
from retry import retry_with_backoff
from logging_config import get_logger

logger = get_logger(__name__)

BASE_DIR = Path(__file__).resolve().parents[2]

url = config.api_base_url

limit = config.api_limit
offset = 0

all_records = []
fields = None
total_records = None
signature = None


@retry_with_backoff(
    max_retries=config.api_max_retries,
    backoff_factor=config.api_retry_backoff,
    initial_delay=1.0,
    exceptions=(requests.RequestException,),
)
def fetch_batch(offset_val: int, limit_val: int) -> dict:
    """Fetch a single batch of close-approach data with retry logic."""
    params = {
        "date-min": config.api_date_min,
        "date-max": config.api_date_max,
        "body": config.api_body,
        "diameter": "true",
        "fullname": "true",
        "sort": "date",
        "limit": limit_val,
        "limit-from": offset_val,
    }

    logger.info("Fetching batch offset=%d, limit=%d", offset_val, limit_val)
    response = requests.get(url, params=params, timeout=config.api_timeout)
    response.raise_for_status()
    return response.json()


while True:

    batch_data = fetch_batch(offset, limit)

    if total_records is None:
        total_records = int(batch_data["total"])
        fields = batch_data["fields"]
        signature = batch_data["signature"]

        logger.info("Total records available: %d", total_records)

    batch = batch_data["data"]

    if not batch:
        break

    all_records.extend(batch)

    logger.info(
        "Retrieved %d records. Total collected: %d",
        len(batch),
        len(all_records),
    )

    offset += len(batch)

    if len(all_records) >= total_records:
        break

if len(all_records) != total_records:
    raise ValueError(
        f"Extraction incomplete! Expected {total_records}, "
        f"but collected {len(all_records)}."
    )

complete_data = {
    "signature": signature,
    "count": len(all_records),
    "fields": fields,
    "data": all_records
}

output_dir = BASE_DIR / "data" / "raw"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "asteroids_raw.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(complete_data, file, indent=4)

logger.info("========== EXTRACTION SUMMARY ==========")
logger.info("Expected records: %d", total_records)
logger.info("Collected records: %d", len(all_records))
logger.info("Records match: %s", len(all_records) == total_records)
logger.info("Saved file: %s", output_file)
logger.info("Extraction completed successfully!")

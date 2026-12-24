import json
import sys
from pathlib import Path
from typing import Any, Optional

import requests

# Allow running this file directly from the repository root.
PIPELINE_DIR = Path(__file__).resolve().parents[2]
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from config import config  # noqa: E402
from logging_config import get_logger  # noqa: E402
from retry import retry_with_backoff  # noqa: E402

logger = get_logger(__name__)


def build_params(offset_val: int, limit_val: int) -> dict[str, Any]:
    """Build query parameters for one CAD API batch."""
    params: dict[str, Any] = {
        "date-min": config.api_date_min,
        "date-max": config.api_date_max,
        "body": config.api_body,
        "diameter": "true",
        "fullname": "true",
        "sort": "date",
        "limit": limit_val,
        "limit-from": offset_val,
    }
    if config.api_key:
        params["api_key"] = config.api_key
    return params


@retry_with_backoff(
    max_retries=config.api_max_retries,
    backoff_factor=config.api_retry_backoff,
    initial_delay=1.0,
    exceptions=(requests.RequestException,),
)
def fetch_batch(
    session: requests.Session,
    offset_val: int,
    limit_val: int,
) -> dict[str, Any]:
    """Fetch a single batch of close-approach data with retry logic."""
    logger.info("Fetching batch offset=%d, limit=%d", offset_val, limit_val)
    response = session.get(
        config.api_base_url,
        params=build_params(offset_val, limit_val),
        timeout=config.api_timeout,
    )
    response.raise_for_status()
    try:
        payload = response.json()
    except ValueError as exc:
        raise requests.RequestException(f"Invalid JSON response from API: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("API response must be a JSON object")
    return payload


def extract_data(output_file: Optional[Path] = None) -> dict[str, Any]:
    """Extract every CAD API page into the raw JSON artifact."""
    limit = config.api_limit
    offset = 0
    all_records: list[list[Any]] = []
    fields: Optional[list[str]] = None
    total_records: Optional[int] = None
    signature: Optional[str] = None

    with requests.Session() as session:
        while True:
            batch_data = fetch_batch(session, offset, limit)

            batch = batch_data.get("data")
            if not isinstance(batch, list):
                raise ValueError("API response is missing a 'data' list")

            if total_records is None:
                try:
                    total_records = int(batch_data["total"])
                    fields = list(batch_data["fields"])
                except (KeyError, TypeError, ValueError) as exc:
                    raise ValueError(f"Malformed API response metadata: {exc}") from exc
                signature = batch_data.get("signature")
                logger.info("Total records available: %d", total_records)

            if not batch:
                break

            if fields is None or any(
                not isinstance(row, list) or len(row) != len(fields) for row in batch
            ):
                raise ValueError("API returned a record with unexpected shape")

            all_records.extend(batch)
            offset += len(batch)

            logger.info(
                "Retrieved %d records. Total collected: %d",
                len(batch),
                len(all_records),
            )

            if len(all_records) >= total_records:
                break

    if total_records is None or fields is None:
        raise ValueError("API returned no metadata")
    if len(all_records) != total_records:
        raise ValueError(
            f"Extraction incomplete! Expected {total_records}, "
            f"but collected {len(all_records)}."
        )

    complete_data = {
        "signature": signature,
        "count": len(all_records),
        "fields": fields,
        "data": all_records,
    }

    output_path = Path(output_file) if output_file is not None else config.raw_file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(complete_data, file, indent=4)

    logger.info("========== EXTRACTION SUMMARY ==========")
    logger.info("Expected records: %d", total_records)
    logger.info("Collected records: %d", len(all_records))
    logger.info("Records match: %s", len(all_records) == total_records)
    logger.info("Saved file: %s", output_path)
    logger.info("Extraction completed successfully!")
    return complete_data


def main() -> None:
    extract_data()


if __name__ == "__main__":
    main()

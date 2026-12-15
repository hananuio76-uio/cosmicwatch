import requests
import json
import logging
from pathlib import Path
import pandas as pd

from config import config
from retry import retry_with_backoff
from logging_config import get_logger

logger = get_logger(__name__)

# API endpoint
url = config.api_base_url

# Base request parameters (pagination handled by limit-from)
base_params = {
    "date-min": config.api_date_min,
    "date-max": config.api_date_max,
    "body": config.api_body,
    "diameter": "true",
    "fullname": "true",
    "limit": config.api_limit,
    "sort": "date",
}


@retry_with_backoff(
    max_retries=config.api_max_retries,
    backoff_factor=config.api_retry_backoff,
    initial_delay=1.0,
    exceptions=(requests.RequestException,),
)
def fetch_page(limit_from: int = 0) -> dict:
    """Fetch a single page of close-approach data from the JPL CAD API.

    Args:
        limit_from: Offset for pagination (0-based).

    Returns:
        Parsed JSON response from the API.
    """
    params = dict(base_params)
    if limit_from > 0:
        params["limit-from"] = limit_from

    logger.info("Fetching page with limit-from=%d, limit=%d", limit_from, config.api_limit)
    response = requests.get(url, params=params, timeout=config.api_timeout)
    response.raise_for_status()
    data = response.json()

    logger.info(
        "API response: count=%s, total=%s, version=%s",
        data.get("count"),
        data.get("total"),
        data.get("signature", {}).get("version", "unknown"),
    )

    return data


def extract_all_data() -> dict:
    """Extract all close-approach records with pagination.

    The JPL CAD API returns at most `limit` records per request. This
    function paginates using `limit-from` until all records are retrieved.

    Returns:
        Combined data dictionary with all records.
    """
    all_records = []
    limit_from = 0
    total_expected = None

    while True:
        data = fetch_page(limit_from=limit_from)

        if total_expected is None:
            total_expected = data.get("total")
            logger.info("Total records expected from API: %s", total_expected)

        page_records = data.get("data", [])
        all_records.extend(page_records)

        logger.info(
            "Page fetched: %d records (cumulative: %d)",
            len(page_records),
            len(all_records),
        )

        # Stop if we got fewer records than the limit (last page)
        if len(page_records) < config.api_limit:
            break

        limit_from += config.api_limit

        # Safety check against API-reported total
        if total_expected is not None and len(all_records) >= total_expected:
            break

    # Reconstruct the response with all records combined
    if all_records:
        # Use the field structure from the last response
        combined = {
            "signature": data.get("signature", {}),
            "count": len(all_records),
            "total": total_expected or len(all_records),
            "fields": data.get("fields", []),
            "data": all_records,
        }
    else:
        combined = data

    logger.info("Total records extracted: %d", len(combined.get("data", [])))
    return combined


# Main extraction
data = extract_all_data()

# inspect response
print("API Version: ", data["signature"]["version"])
print("Total records returned", data["count"])
print("Available fields:", data["fields"])

# save response
output_dir = Path("data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "asteroids_raw.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4)

print("\nRaw data saved successfully!")
print("File Location: ", output_file)

# convert API records into dataframes
df = pd.DataFrame(data["data"], columns=data["fields"])

# inspect dataframes
print("\nFirst 5 records: ")
print(df.head())

print("\nLast 5 records: ")
print(df.tail())

print("\nDataframe dimensions: ")
print(df.shape)  # here shape -> returns a tuple

print("\nColumn information: ")
print(df.info())

# Convert numeric columns
numeric_columns = [
    "jd",
    "dist",
    "dist_min",
    "dist_max",
    "v_rel",
    "v_inf",
    "h",
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# inspect updated data types
print("\nUpdated column information: ")
df.info()

print("\nFirst 5 records after conversion: ")
print(df.head())


print("\nMissing values in each column:")
print(df.isnull().sum())

print("\nMissing value percentages: ")
print((df.isnull().sum() / len(df)) * 100)

print("\nOriginal t_sigma_f values:")
print([row[data["fields"].index("t_sigma_f")] for row in data["data"][:10]])

df["cd"] = pd.to_datetime(
    df["cd"],
    format="%Y-%b-%d %H:%M",
    errors="coerce"
)

print("\nDate column information:")
print(df["cd"].dtype)

print("\nFirst five dates:")
print(df["cd"].head())

print("\nData types:")
print(df.dtypes)

print("\nDuplicate records:")
print(df.duplicated().sum())

print("\nMissing values:")
print(df.isnull().sum())

print("\nStatistical summary:")
print(df.describe())
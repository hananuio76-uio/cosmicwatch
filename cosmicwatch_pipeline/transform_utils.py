import pandas as pd
from pydantic import ValidationError
from validation import AsteroidRecord
from logging_config import get_logger

logger = get_logger(__name__)

def load_data(file_path):
    import json
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
    logger.info("Raw records loaded: %d", len(data["data"]))
    return pd.DataFrame(data["data"], columns=data["fields"])

def clean_data(df):
    numeric_columns = [
        "orbit_id", "jd", "dist", "dist_min", "dist_max",
        "v_rel", "v_inf", "h", "diameter", "diameter_sigma"
    ]
    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors="coerce")
    
    df["cd"] = pd.to_datetime(df["cd"], format="%Y-%b-%d %H:%M", errors="coerce")
    df = df.drop_duplicates().reset_index(drop=True)
    return df

def validate_data(df):
    valid_records = []
    invalid_records = 0
    for record in df.to_dict(orient="records"):
        cleaned_record = {key: (None if pd.isna(value) else value) for key, value in record.items()}
        try:
            asteroid = AsteroidRecord.model_validate(cleaned_record)
            valid_records.append(asteroid.model_dump())
        except ValidationError:
            invalid_records += 1
    return pd.DataFrame(valid_records), invalid_records

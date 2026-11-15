
import json
from pathlib import Path
import pandas as pd

# 1. Load raw JSON
input_file = Path("data/raw/asteroids_raw.json")

with open(input_file, "r", encoding="utf-8") as file:
    data = json.load(file)

print("Raw records loaded:", len(data["data"]))

# 2. Convert records into a DataFrame
df = pd.DataFrame(data["data"], columns=data["fields"])

# 3. Convert numerical columns
numeric_columns = [
    "orbit_id",
    "jd",
    "dist",
    "dist_min",
    "dist_max",
    "v_rel",
    "v_inf",
    "h",
    "diameter",
    "diameter_sigma"
]

for column in numeric_columns:
    if column in df.columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

# 4. Convert close-approach dates
df["cd"] = pd.to_datetime(
    df["cd"],
    format="%Y-%b-%d %H:%M",
    errors="coerce"
)

# 5. Remove completely duplicated records
df = df.drop_duplicates().reset_index(drop=True)

print("\nRecords after duplicate removal:", len(df))

# 6. Inspect diameter information
print("\nRecords with available diameter:")
print(
    df.loc[
        df["diameter"].notna(),
        ["des", "cd", "diameter", "diameter_sigma", "h"]
    ]
)

print("\nDiameter data types:")
print(df[["diameter", "diameter_sigma"]].dtypes)

# 7. Data validation

invalid_des = (
    df["des"].isna()
    | (df["des"].astype("string").str.strip() == "")
)

invalid_dates = (
    df["cd"].isna()
    | ~df["cd"].between(
        pd.Timestamp("2024-01-01"),
        pd.Timestamp("2025-12-31 23:59:59")
    )
)

invalid_dist = df["dist"].isna() | (df["dist"] <= 0)

invalid_v_rel = df["v_rel"].isna() | (df["v_rel"] <= 0)

invalid_v_inf = df["v_inf"].notna() & (df["v_inf"] <= 0)

invalid_h = df["h"].notna() & (df["h"] <= 0)

invalid_distance_range = (
    df["dist_min"].isna()
    | df["dist_max"].isna()
    | (df["dist_min"] <= 0)
    | (df["dist_max"] <= 0)
    | (df["dist_min"] > df["dist"])
    | (df["dist"] > df["dist_max"])
)

invalid_diameter = (
    df["diameter"].notna()
    & (df["diameter"] <= 0)
)

print("\n========== DATA VALIDATION REPORT ==========")
print("Invalid asteroid designations:", invalid_des.sum())
print("Invalid dates:", invalid_dates.sum())
print("Invalid distances:", invalid_dist.sum())
print("Invalid relative velocities:", invalid_v_rel.sum())
print("Invalid velocities at infinity:", invalid_v_inf.sum())
print("Invalid absolute magnitudes:", invalid_h.sum())
print("Invalid distance ranges:", invalid_distance_range.sum())
print("Invalid available diameters:", invalid_diameter.sum())

# 8. Remove records with invalid essential information
original_records = len(df)

invalid_essential = (
    invalid_des
    | invalid_dates
    | invalid_dist
    | invalid_v_rel
)

df = df.loc[~invalid_essential].copy()

# Clean invalid optional numerical values
df.loc[df["v_inf"] <= 0, "v_inf"] = float("nan")
df.loc[df["h"] <= 0, "h"] = float("nan")
df.loc[df["diameter"] <= 0, "diameter"] = float("nan")
df.loc[df["diameter_sigma"] <= 0, "diameter_sigma"] = float("nan")

# Remove invalid distance bounds without deleting otherwise valid records
df.loc[
    invalid_distance_range.loc[df.index],
    ["dist_min", "dist_max"]
] = float("nan")

df = df.reset_index(drop=True)

print("\n========== CLEANING SUMMARY ==========")
print("Original records:", original_records)
print("Removed invalid essential records:", original_records - len(df))
print("Remaining valid records:", len(df))

# 9. Statistical inspection
print("\n========== CLEANED DATASET INFORMATION ==========")
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print("\nDataset dimensions:")
print(df.shape)

print("\nStatistical summary:")
print(df.describe())

# 10. Export processed dataset
output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "asteroids_clean.csv"

df.to_csv(output_file, index=False)

print("\n========== TRANSFORMATION SUMMARY ==========")
print("Processed records:", len(df))
print("Processed columns:", len(df.columns))
print("Saved file:", output_file)
print("Transformation completed!")

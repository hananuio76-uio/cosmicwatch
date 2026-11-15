import json
from pathlib import Path
import pandas as pd

# 1. Load the extracted JSON file
input_file = Path("data/raw/asteroids_raw.json")

with open(input_file, "r", encoding="utf-8") as file:
    data = json.load(file)

# 2. Verify record count
print("Total records:", len(data["data"]))
print("API count:", data["count"])

# 3. Verify fields
print("\nNumber of fields:", len(data["fields"]))
print("Field names:", data["fields"])

# 4. Verify record structure
record_lengths = set(len(row) for row in data["data"])

print("\nRecord lengths:", record_lengths)

# 5. Convert into DataFrame for date inspection
df = pd.DataFrame(data["data"], columns=data["fields"])

df["cd"] = pd.to_datetime(
    df["cd"],
    format="%Y-%b-%d %H:%M",
    errors="coerce"
)

print("\nFirst approach:", df["cd"].min())
print("Last approach:", df["cd"].max())

# 6. Check duplicate records
print("\nDuplicate rows:", df.duplicated().sum())

# 7. Final verification
print("\nVerification complete!")
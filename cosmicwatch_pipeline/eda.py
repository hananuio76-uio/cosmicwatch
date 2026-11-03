
import sqlite3
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# 1. LOAD DATA
# ==========================================

connection = sqlite3.connect("data/database/cosmicwatch.db")

df = pd.read_sql_query(
    "SELECT * FROM asteroid_approaches",
    connection
)

connection.close()

os.makedirs("data/processed", exist_ok=True)
os.makedirs("data/visualizations", exist_ok=True)

if df.empty:
    raise ValueError("Database contains no records!")

df["cd"] = pd.to_datetime(df["cd"], errors="coerce")

print("\n========== DATA OVERVIEW ==========")

print(df.head())
print("\nShape:", df.shape)
print("\nColumns:", df.columns.tolist())

print("\nDataFrame Information:")
df.info()


# ==========================================
# 2. MISSING VALUE ANALYSIS
# ==========================================

print("\n========== MISSING VALUE ANALYSIS ==========")

print(df.isnull().sum())

missing_percentage = (df.isnull().sum() / len(df)) * 100

print("\nMissing Value Percentage:")
print(missing_percentage.round(2))


# ==========================================
# 3. STATISTICAL ANALYSIS
# ==========================================

print("\n========== STATISTICAL SUMMARY ==========")

print(df.describe())

print("\nDistance Statistics:")
print(df["dist"].describe())

print("\nVelocity Statistics:")
print(df["v_rel"].describe())


# ==========================================
# 4. CLOSEST AND FASTEST ASTEROIDS
# ==========================================

print("\n========== EXTREME APPROACHES ==========")

closest = df.loc[df["dist"].idxmin()]

print("\nClosest Asteroid:")
print(closest[["des", "cd", "dist", "v_rel"]])

fastest = df.loc[df["v_rel"].idxmax()]

print("\nFastest Asteroid:")
print(fastest[["des", "cd", "dist", "v_rel"]])


# ==========================================
# 5. DATE AND YEAR ANALYSIS
# ==========================================

df["year"] = df["cd"].dt.year

yearly_counts = df.groupby("year").size()

print("\n========== YEARLY APPROACHES ==========")
print(yearly_counts)

yearly_analysis = df.groupby("year").agg({
    "dist": "mean",
    "v_rel": "mean"
})

print("\nYearly Average Distance and Velocity:")
print(yearly_analysis)


# ==========================================
# 6. TOP 10 ANALYSIS
# ==========================================

print("\n========== TOP 10 CLOSEST ==========")

closest_10 = df.nsmallest(10, "dist")

print(
    closest_10[["des", "cd", "dist", "v_rel"]]
    .to_string(index=False)
)

print("\n========== TOP 10 FASTEST ==========")

fastest_10 = df.nlargest(10, "v_rel")

print(
    fastest_10[["des", "cd", "dist", "v_rel"]]
    .to_string(index=False)
)


# ==========================================
# 7. OUTLIER DETECTION (IQR)
# ==========================================

print("\n========== VELOCITY OUTLIERS ==========")

Q1 = df["v_rel"].quantile(0.25)
Q3 = df["v_rel"].quantile(0.75)

IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

outliers = df[
    (df["v_rel"] < lower_bound) |
    (df["v_rel"] > upper_bound)
]

print("Lower Bound:", lower_bound)
print("Upper Bound:", upper_bound)
print("Total Outliers:", len(outliers))

print(
    outliers[["des", "cd", "v_rel"]]
    .to_string(index=False)
)


# ==========================================
# 8. CORRELATION ANALYSIS
# ==========================================

print("\n========== CORRELATION ANALYSIS ==========")

correlation = df["dist"].corr(df["v_rel"])

print("Distance vs Velocity:", correlation)

correlation_columns = [
    "dist",
    "dist_min",
    "dist_max",
    "v_rel",
    "v_inf",
    "h"
]

correlation_matrix = df[correlation_columns].corr()

print("\nCorrelation Matrix:")
print(correlation_matrix)


# ==========================================
# 9. DUPLICATE AND MISSING DATA CHECKS
# ==========================================

print("\n========== DATA QUALITY CHECKS ==========")

print("Duplicate Records:", df.duplicated().sum())

print("\nAvailable Diameter Measurements:")

print(
    df[["des", "diameter", "diameter_sigma"]]
    .dropna(subset=["diameter"])
    .to_string(index=False)
)


# ==========================================
# 10. DATA VALIDATION
# ==========================================

print("\n========== DATA VALIDATION ==========")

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

invalid_orbit = df["orbit_id"].isna() | (df["orbit_id"] <= 0)

print("Invalid designations:", invalid_des.sum())
print("Invalid dates:", invalid_dates.sum())
print("Invalid distances:", invalid_dist.sum())
print("Invalid velocities:", invalid_v_rel.sum())
print("Invalid orbit IDs:", invalid_orbit.sum())

# Create cleaned DataFrame using the same
# essential validation rules as transform.py

invalid_essential = (
    invalid_des
    | invalid_dates
    | invalid_dist
    | invalid_v_rel
)

clean_df = df.loc[~invalid_essential].copy()

clean_df = clean_df.drop_duplicates().reset_index(drop=True)

print("\n========== CLEANED DATASET ==========")

print("Original Records:", len(df))
print("Cleaned Records:", len(clean_df))
print("Removed Records:", len(df) - len(clean_df))

print("\nRemaining Missing Values:")
print(clean_df.isnull().sum())

# Export cleaned data
clean_df.to_csv(
    "data/processed/asteroids_cleaned.csv",
    index=False
)

print("\nCleaned CSV exported successfully.")

# Use cleaned dataset for visualizations
df = clean_df.copy()


# ==========================================
# 11. VISUALIZATION 1: YEARLY BAR CHART
# ==========================================

yearly_counts = df.groupby("year").size()

ax = yearly_counts.plot(kind="bar", figsize=(8, 5))

plt.title("Asteroid Close Approaches Per Year")
plt.xlabel("Year")
plt.ylabel("Number of Approaches")
plt.xticks(rotation=0)

for i, value in enumerate(yearly_counts):
    ax.text(i, value + 20, str(value), ha="center")

plt.tight_layout()

plt.savefig(
    "data/visualizations/yearly_approaches.png",
    dpi=300
)

plt.show()
plt.close()


# ==========================================
# 12. VISUALIZATION 2: DISTANCE HISTOGRAM
# ==========================================

plt.figure(figsize=(8, 5))

plt.hist(df["dist"], bins=20, edgecolor="black")

plt.title("Distribution of Asteroid Distances")
plt.xlabel("Distance (AU)")
plt.ylabel("Number of Asteroids")

plt.tight_layout()

plt.savefig(
    "data/visualizations/distance_distribution.png",
    dpi=300
)

plt.show()
plt.close()


# ==========================================
# 13. VISUALIZATION 3: VELOCITY HISTOGRAM
# ==========================================

plt.figure(figsize=(8, 5))

plt.hist(df["v_rel"], bins=20, edgecolor="black")

plt.title("Distribution of Relative Velocities")
plt.xlabel("Relative Velocity (km/s)")
plt.ylabel("Number of Asteroids")

plt.tight_layout()

plt.savefig(
    "data/visualizations/velocity_distribution.png",
    dpi=300
)

plt.show()
plt.close()


# ==========================================
# 14. VISUALIZATION 4: SCATTER PLOT
# ==========================================

plt.figure(figsize=(8, 5))

plt.scatter(df["dist"], df["v_rel"], alpha=0.5)

plt.title("Asteroid Distance vs Relative Velocity")
plt.xlabel("Distance (AU)")
plt.ylabel("Relative Velocity (km/s)")

plt.tight_layout()

plt.savefig(
    "data/visualizations/distance_vs_velocity.png",
    dpi=300
)

plt.show()
plt.close()


# ==========================================
# 15. VISUALIZATION 5: YEARLY VELOCITY
# ==========================================

yearly_analysis = df.groupby("year").agg({
    "dist": "mean",
    "v_rel": "mean"
})

yearly_analysis["v_rel"].plot(kind="bar", figsize=(8, 5))

plt.title("Average Asteroid Velocity Per Year")
plt.xlabel("Year")
plt.ylabel("Average Velocity (km/s)")
plt.xticks(rotation=0)

plt.tight_layout()

plt.savefig(
    "data/visualizations/yearly_velocity.png",
    dpi=300
)

plt.show()
plt.close()


# ==========================================
# 16. VISUALIZATION 6: BOXPLOT
# ==========================================

plt.figure(figsize=(8, 5))

plt.boxplot(df["v_rel"])

plt.title("Asteroid Relative Velocity Outliers")
plt.ylabel("Relative Velocity (km/s)")

plt.tight_layout()

plt.savefig(
    "data/visualizations/velocity_boxplot.png",
    dpi=300
)

plt.show()
plt.close()


# ==========================================
# 17. VISUALIZATION 7: CORRELATION HEATMAP
# ==========================================

correlation_matrix = df[correlation_columns].corr()

plt.figure(figsize=(10, 7))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)

plt.title("Asteroid Data Correlation Heatmap")

plt.tight_layout()

plt.savefig(
    "data/visualizations/correlation_heatmap.png",
    dpi=300
)

plt.show()
plt.close()


# ==========================================
# PROJECT COMPLETE
# ==========================================

print("\n========== EDA PROCESS COMPLETED ==========")
print("Total Records Analyzed:", len(df))
print("Cleaned Records:", len(clean_df))
print("Visualizations Saved: 7")
print("EDA execution completed successfully.")

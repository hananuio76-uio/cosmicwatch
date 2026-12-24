import json
import sqlite3
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from logging_config import get_logger  # noqa: E402
from stats_engine import (  # noqa: E402
    get_basic_stats,
    get_outliers,
    get_yearly_analysis,
)

logger = get_logger(__name__)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "database" / "cosmicwatch.db"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
VISUALIZATIONS_DIR = BASE_DIR / "data" / "visualizations"


def load_database(db_path: Path = DB_PATH) -> pd.DataFrame:
    """Read the loaded SQLite table and derive the calendar year."""
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")

    with sqlite3.connect(db_path) as connection:
        df = pd.read_sql_query("SELECT * FROM asteroid_approaches", connection)

    if df.empty:
        raise ValueError("Database contains no records!")

    df["cd"] = pd.to_datetime(df["cd"], errors="coerce")
    df["year"] = df["cd"].dt.year
    if df["cd"].isna().any():
        raise ValueError("Database contains unparseable approach dates")
    return df


def build_report(df: pd.DataFrame) -> dict[str, Any]:
    """Assemble the JSON-serializable EDA report."""
    return {
        "summary": get_basic_stats(df),
        "outliers": get_outliers(df, "v_rel"),
        "yearly": get_yearly_analysis(df),
    }


def build_findings(df: pd.DataFrame, report: dict[str, Any]) -> str:
    """Format concise human-readable findings for eda_findings.txt."""
    summary = report["summary"]
    outliers = report["outliers"]
    yearly = report["yearly"]
    closest = df.loc[df["dist"].idxmin()]
    fastest = df.loc[df["v_rel"].idxmax()]

    yearly_counts = ", ".join(
        f"{year}: {values['dist_count']}" for year, values in sorted(yearly.items())
    )
    yearly_velocity = ", ".join(
        f"{year}: {values['v_rel_mean']:.3f} km/s"
        for year, values in sorted(yearly.items())
    )

    return "\n".join(
        [
            "CosmicWatch EDA Findings",
            "=========================",
            f"Total close approaches: {summary['total_records']}",
            f"Approaches per year: {yearly_counts}",
            "",
            "Approach distance (AU)",
            f"  Mean:   {summary['mean_dist']:.6f}",
            f"  Median: {summary['median_dist']:.6f}",
            f"  Std:    {summary['std_dist']:.6f}",
            f"  Min:    {summary['min_dist']:.6f} ({str(closest['des']).strip()})",
            f"  Max:    {summary['max_dist']:.6f}",
            "",
            "Relative velocity (km/s)",
            f"  Mean:   {summary['mean_v_rel']:.6f}",
            f"  Median: {summary['median_v_rel']:.6f}",
            f"  Max:    {summary['max_v_rel']:.6f} ({str(fastest['des']).strip()})",
            f"  Mean by year: {yearly_velocity}",
            "",
            "Relationships and data quality",
            f"  Pearson r (distance vs relative velocity): {summary['pearson_dist_v_rel']:.6f}",
            f"  Velocity IQR outliers (1.5 x IQR): {outliers['count']}",
            f"  IQR fences: {outliers['lower_bound']:.4f} to {outliers['upper_bound']:.4f} km/s",
            f"  Measured diameters: {summary['measured_diameter']}",
            f"  Missing diameters (kept as null, not zero): {summary['missing_diameter']}",
            "",
            "Visualizations",
            "  - distance_distribution.png",
            "  - velocity_distribution.png",
            "  - yearly_approaches.png",
            "  - yearly_velocity.png",
            "  - distance_vs_velocity.png",
            "  - correlation_heatmap.png",
            "  - velocity_boxplot.png",
            "",
        ]
    )


def generate_plots(df: pd.DataFrame, output_dir: Path = VISUALIZATIONS_DIR) -> list[Path]:
    """Render the EDA chart set with Matplotlib/Seaborn (headless Agg backend)."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    sns.set_theme(style="whitegrid", context="notebook")

    distance_mean = float(df["dist"].mean())
    distance_median = float(df["dist"].median())
    velocity_mean = float(df["v_rel"].mean())
    velocity_median = float(df["v_rel"].median())
    yearly_counts = df["year"].value_counts().sort_index()
    yearly_velocity = df.groupby("year")["v_rel"].mean().sort_index()

    # 1. Approach distance distribution
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df["dist"], bins=40, kde=True, color="#38bdf8", ax=ax)
    ax.axvline(distance_mean, color="#f59e0b", linestyle="--", label=f"Mean {distance_mean:.4f}")
    ax.axvline(distance_median, color="#ef4444", linestyle=":", label=f"Median {distance_median:.4f}")
    ax.set_title("Distribution of Asteroid Approach Distances")
    ax.set_xlabel("Distance from Earth (AU)")
    ax.set_ylabel("Number of approaches")
    ax.legend()
    fig.tight_layout()
    path = output_dir / "distance_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    # 2. Relative velocity distribution
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df["v_rel"], bins=40, kde=True, color="#a78bfa", ax=ax)
    ax.axvline(velocity_mean, color="#f59e0b", linestyle="--", label=f"Mean {velocity_mean:.2f}")
    ax.axvline(velocity_median, color="#ef4444", linestyle=":", label=f"Median {velocity_median:.2f}")
    ax.set_title("Distribution of Relative Velocities")
    ax.set_xlabel("Relative velocity (km/s)")
    ax.set_ylabel("Number of approaches")
    ax.legend()
    fig.tight_layout()
    path = output_dir / "velocity_distribution.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    # 3. Approaches per year
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.barplot(x=[str(y) for y in yearly_counts.index], y=yearly_counts.values, color="#34d399", ax=ax)
    ax.set_title("Close Approaches per Year")
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of approaches")
    for index, value in enumerate(yearly_counts.values):
        ax.text(index, value, str(int(value)), ha="center", va="bottom")
    fig.tight_layout()
    path = output_dir / "yearly_approaches.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    # 4. Mean relative velocity per year
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.barplot(x=[str(y) for y in yearly_velocity.index], y=yearly_velocity.values, color="#fbbf24", ax=ax)
    ax.set_title("Mean Relative Velocity per Year")
    ax.set_xlabel("Year")
    ax.set_ylabel("Mean relative velocity (km/s)")
    for index, value in enumerate(yearly_velocity.values):
        ax.text(index, value, f"{value:.2f}", ha="center", va="bottom")
    fig.tight_layout()
    path = output_dir / "yearly_velocity.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    # 5. Distance vs relative velocity scatter
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.regplot(
        data=df,
        x="dist",
        y="v_rel",
        ax=ax,
        scatter_kws={"alpha": 0.35, "s": 18, "color": "#38bdf8"},
        line_kws={"color": "#f97316"},
    )
    correlation = float(df["dist"].corr(df["v_rel"]))
    ax.set_title(f"Approach Distance vs Relative Velocity (Pearson r = {correlation:.3f})")
    ax.set_xlabel("Distance from Earth (AU)")
    ax.set_ylabel("Relative velocity (km/s)")
    fig.tight_layout()
    path = output_dir / "distance_vs_velocity.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    # 6. Correlation heatmap
    correlation_columns = [
        column
        for column in ["dist", "dist_min", "dist_max", "v_rel", "v_inf", "h"]
        if column in df.columns
    ]
    correlation_matrix = df[correlation_columns].corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(
        correlation_matrix,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        square=True,
        ax=ax,
    )
    ax.set_title("Asteroid Feature Correlation Heatmap")
    fig.tight_layout()
    path = output_dir / "correlation_heatmap.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    # 7. Velocity spread and IQR outliers by year
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(data=df, x="year", y="v_rel", color="#60a5fa", ax=ax)
    ax.set_title("Relative Velocity Distribution and IQR Outliers by Year")
    ax.set_xlabel("Year")
    ax.set_ylabel("Relative velocity (km/s)")
    fig.tight_layout()
    path = output_dir / "velocity_boxplot.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    paths.append(path)

    return paths


def run_eda(
    db_path: Path = DB_PATH,
    processed_dir: Path = PROCESSED_DIR,
    plots_dir: Path = VISUALIZATIONS_DIR,
) -> dict[str, Any]:
    """Run EDA, write the report, findings text and chart PNGs."""
    df = load_database(db_path)
    report = build_report(df)

    processed_dir = Path(processed_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)
    report_path = processed_dir / "analysis_report.json"
    findings_path = processed_dir / "eda_findings.txt"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)
        file.write("\n")

    findings_path.write_text(build_findings(df, report), encoding="utf-8")
    plot_paths = generate_plots(df, plots_dir)

    logger.info("EDA report generated at %s", report_path)
    logger.info("EDA findings generated at %s", findings_path)
    logger.info("Generated %d visualizations in %s", len(plot_paths), plots_dir)
    return report


def main() -> None:
    run_eda()


if __name__ == "__main__":
    main()

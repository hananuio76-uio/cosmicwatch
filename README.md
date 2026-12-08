# CosmicWatch — Near-Earth Object Intelligence System

A premium dark-mode analytics dashboard for **near-Earth asteroid close approaches (2024–2025)**, built on top of the CosmicWatch Python ETL/EDA pipeline and the [NASA/JPL SBDB Close-Approach Data API](https://ssd-api.jpl.nasa.gov/cad.api).

> **This is a historical dataset, not live tracking.** No collision predictions or impact-risk assessments are made anywhere in this project.

## What it shows

| Page | Contents |
| --- | --- |
| **Overview** | KPI cards, yearly approaches chart, distance and velocity histograms, interactive distance-vs-velocity scatter (Pearson r), closest and fastest record highlights |
| **Distance Analysis** | Distance statistics, histogram, yearly comparison, Top-10 closest table, year and distance-range filters |
| **Velocity Analysis** | Velocity statistics, distribution, yearly comparison, boxplot (overall and per year), IQR outlier analysis (85 outliers), Top-10 fastest |
| **Correlation Analysis** | 6-variable Pearson heatmap, distance × velocity headline statistic with plain-language interpretation, interactive scatter |
| **Asteroid Explorer** | Full 3,461-record table: search, year/distance/velocity filters, sorting, pagination, detail modal, CSV export |
| **Data Quality** | Validation results, missing-value profile, column information, full data dictionary |
| **About Project** | ETL pipeline architecture diagram and stage-by-stage explanation |

Every KPI, chart and statistic is computed at runtime from the actual `asteroid_approaches` SQLite table. Missing diameters are shown as “Not measured”, never as zero.

## Architecture

```text
Python ETL Pipeline                         Dashboard
─────────────────────                       ────────────────────
NASA/JPL CAD API
       │
       ▼
Batch Extraction
       │
       ▼
asteroids_raw.json
       │
       ▼
Pandas Transformation
       │
       ▼
Pydantic Validation
       │
       ▼
asteroids_clean.csv
       │
       ▼
SQLite Database
       │
       ▼
cosmicwatch.db
       │
       │  (read-only)
       ▼
src/lib/cw/db.ts
       │
       ▼
/api/data
       │
       ▼
React UI
(Next.js + TypeScript + Tailwind + Recharts)
```

The dashboard reads the SQLite file in `db/cosmicwatch.db`. If the database file is missing, it falls back to the processed CSV (`db/asteroids_clean.csv`).

## Requirements

- **Node.js ≥ 20** (or Bun ≥ 1.1)
- npm / bun
- Python 3.10+
- Python dependencies listed in `cosmicwatch_pipeline/requirements.txt`
- Dataset files included in the project:
  - `db/cosmicwatch.db`
  - `db/asteroids_clean.csv`

## Launch instructions

```bash
# 1. Install dashboard dependencies
npm install

# 2. Start the development server
npm run dev

# 3. Open the dashboard
# http://localhost:3000
```

Production build:

```bash
npm run build
npm start
```

## Data pipeline

The existing Python ETL/EDA pipeline is located in the `cosmicwatch_pipeline/` directory.

To regenerate the dataset from scratch, run these commands from the project root:

```bash
# 1. Install Python dependencies
python -m pip install -r cosmicwatch_pipeline/requirements.txt

# 2. Extract historical data from NASA/JPL CAD API
python cosmicwatch_pipeline/data/raw/extract_all.py

# 3. Verify raw data
python cosmicwatch_pipeline/data/raw/verify_data.py

# 4. Transform, clean and validate records
python cosmicwatch_pipeline/transform.py

# 5. Load validated records into SQLite
python cosmicwatch_pipeline/load.py

# 6. Generate EDA analysis and visualizations
python cosmicwatch_pipeline/eda.py
```

The pipeline generates:

- Raw JSON: `cosmicwatch_pipeline/data/raw/asteroids_raw.json`
- Processed CSV: `cosmicwatch_pipeline/data/processed/asteroids_clean.csv`
- SQLite database: `cosmicwatch_pipeline/data/database/cosmicwatch.db`
- EDA findings: `cosmicwatch_pipeline/data/processed/eda_findings.txt`
- Visualizations: `cosmicwatch_pipeline/data/visualizations/`

To synchronize the dashboard after regenerating the pipeline data, copy the processed CSV and SQLite database into the dashboard's `db/` directory.

## Dataset facts (verified from the updated loaded records)

- **3,461** close approaches:
  - **1,662** in 2024
  - **1,799** in 2025
- Mean distance: **0.020403 AU**
- Median distance: **0.017976 AU**
- Distance window: **0–0.05 AU**
- Mean relative velocity: **10.692895 km/s**
- Maximum relative velocity: **39.894881 km/s** (2024 WS1)
- Closest approach: **2025 UC11** at **0.000044 AU** (approximately 0.02 lunar distances)
- Pearson r (distance × velocity): **−0.048558** — negligible linear association
- **85** statistical velocity outliers (1.5 × IQR rule, not hazard classifications)
- **9** records with measured diameters
- **3,452** records without measured diameters (unavailable does not mean zero)

## Project layout

```text
cosmicwatch_pipeline/
    data/
        raw/
            extract_all.py
            verify_data.py
            asteroids_raw.json
        processed/
            asteroids_clean.csv
            eda_findings.txt
        database/
            cosmicwatch.db
        visualizations/
    validation.py
    transform.py
    load.py
    eda.py
    requirements.txt

db/
    cosmicwatch.db
    asteroids_clean.csv

src/
    app/
    lib/
        cw/
            db.ts
            stats.ts
            types.ts
    components/
        cw/
            shell.tsx
            store.tsx
            charts.tsx
            views/
```

## Credits

Data: NASA/JPL Solar System Dynamics — SBDB Close-Approach Data API (cad.api).

CosmicWatch is an educational data engineering and analytics project. It is not affiliated with NASA or JPL.
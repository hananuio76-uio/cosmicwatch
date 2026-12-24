# CosmicWatch — Near-Earth Asteroid Close Approach ETL & EDA Pipeline

An end-to-end ETL and exploratory data analysis project for **near-Earth asteroid close approaches (2024–2025)**, using the public [NASA/JPL SBDB Close-Approach Data API](https://ssd-api.jpl.nasa.gov/cad.api), **Python (Requests, Pandas, Pydantic, Matplotlib, Seaborn)**, **SQLite**, and a **Next.js dashboard** for interactive exploration.

> This is a historical dataset, not live tracking. No collision predictions or impact-risk assessments are made anywhere in this project.

## Checklist

- **Runs locally:** Python 3.11+ and Node.js 24+ with npm.
- **Data from an API:** NASA/JPL CAD API; API endpoint and optional `NASA_API_KEY` live in `.env` (see `.env.example`).
- **Cleaned with Pandas:** type coercion, duplicate removal, invalid-row filtering, missing-value handling.
- **Validated with Pydantic:** `AsteroidRecord` validates types, positive measurements, date range, distance ordering, whitespace trimming, and rejects extra fields.
- **Saved to CSV:** `cosmicwatch_pipeline/data/processed/asteroids_clean.csv`.
- **EDA outputs:** JSON report, text findings, and seven Matplotlib/Seaborn charts.

## Quick start (dashboard)

```bash
npm install
cp .env.example .env   # optional: add NASA_API_KEY if your endpoint requires one
npm run dev            # http://localhost:3000
```

Production build:

```bash
npm run build
npm start
```

The dashboard reads `db/cosmicwatch.db` (read-only), with `db/asteroids_clean.csv` as a fallback when SQLite is unavailable.

## Data pipeline

The public JPL CAD API is keyless. Create a local `.env` from `.env.example`; if you have an API key for a key-restricted gateway or mirror, set `NASA_API_KEY` there and it is sent as the `api_key` query parameter. `.env` is gitignored.

Run from the repository root:

```bash
# 1. Install Python dependencies (use a virtual environment)
python3 -m venv .venv
.venv/bin/pip install -r cosmicwatch_pipeline/requirements.txt

# 2. Extract every API page into raw JSON
.venv/bin/python cosmicwatch_pipeline/data/raw/extract_all.py

# 3. Verify raw structure and Pydantic validation of the raw payload
.venv/bin/python cosmicwatch_pipeline/data/raw/verify_data.py

# 4. Clean with pandas, validate with Pydantic, and write the CSV
.venv/bin/python cosmicwatch_pipeline/transform.py

# 5. Load the clean CSV into SQLite and verify the table/index
.venv/bin/python cosmicwatch_pipeline/load.py

# 6. Generate the EDA report, findings text, and Matplotlib/Seaborn plots
.venv/bin/python cosmicwatch_pipeline/eda.py

# 7. Sync pipeline outputs into the dashboard
npm run sync:data
```

Pipeline outputs:

| Stage | Output |
| --- | --- |
| Extract | `cosmicwatch_pipeline/data/raw/asteroids_raw.json` |
| Clean + validate | `cosmicwatch_pipeline/data/processed/asteroids_clean.csv` |
| Load | `cosmicwatch_pipeline/data/database/cosmicwatch.db` (table `asteroid_approaches`, indexed on `cd`) |
| EDA report | `cosmicwatch_pipeline/data/processed/analysis_report.json` |
| EDA findings | `cosmicwatch_pipeline/data/processed/eda_findings.txt` |
| EDA plots | `cosmicwatch_pipeline/data/visualizations/*.png` |
| Dashboard copies | `db/cosmicwatch.db`, `db/asteroids_clean.csv`, `public/data/report.json` |

## EDA findings (verified from loaded records)

- **3,461** close approaches: **1,662** in 2024 and **1,799** in 2025.
- Mean approach distance **0.020403 AU**, median **0.017976 AU**, range **0.000044–0.049992 AU**.
- Mean relative velocity **10.692895 km/s**, median **9.751700 km/s**, maximum **39.894881 km/s** (2024 WS1).
- Closest approach: **2025 UC11** at **0.000044 AU**.
- Pearson r (distance × relative velocity) **−0.048558** — a negligible linear association.
- **85** statistical velocity outliers using the 1.5 × IQR rule (statistical only, not hazard classifications).
- Only **9** records have measured diameters; **3,452** are missing and kept as null, never as zero.

### Selected EDA plots

![Distance distribution](cosmicwatch_pipeline/data/visualizations/distance_distribution.png)

![Velocity distribution](cosmicwatch_pipeline/data/visualizations/velocity_distribution.png)

![Distance vs relative velocity](cosmicwatch_pipeline/data/visualizations/distance_vs_velocity.png)

![Velocity boxplot by year](cosmicwatch_pipeline/data/visualizations/velocity_boxplot.png)

All seven charts (also `yearly_approaches.png`, `yearly_velocity.png`, and `correlation_heatmap.png`) are in `cosmicwatch_pipeline/data/visualizations/`, and the text summary is in `cosmicwatch_pipeline/data/processed/eda_findings.txt`.

## Dashboard

| Page | Contents |
| --- | --- |
| **Overview** | KPI cards, yearly approaches, distance/velocity histograms, interactive scatter and 3D scene |
| **3D Intelligence** | Interactive near-Earth object scene |
| **Distance Analysis** | Distance statistics, distributions, yearly comparison, Top-10 closest and filters |
| **Velocity Analysis** | Velocity statistics, distributions, boxplot, IQR outliers and Top-10 fastest |
| **Correlation Analysis** | Feature correlation heatmap and distance × velocity interpretation |
| **Asteroid Explorer** | All 3,461 records with search, filters, sorting, pagination, detail modal and CSV export |
| **Data Quality** | Validation results, missing-value profile and data dictionary |
| **About Project** | ETL/EDA architecture and stage-by-stage explanation |

Every statistic is computed from the loaded `asteroid_approaches` records. Missing diameters display as “Not measured”, never zero.

## Tests and CI

```bash
# Python unit/integration tests (29 tests)
.venv/bin/python -m pytest cosmicwatch_pipeline/tests -q

# TypeScript typecheck, lint, build
npm run typecheck
npm run lint
npm run build
```

CI (`.github/workflows/ci.yml`) runs pytest and raw-data verification for Python, plus lint, typecheck, data-sync freshness check and production build for the dashboard.

## Project layout

```text
cosmicwatch_pipeline/
    config.py                 # Environment/config + paths (.env loaded from repo root)
    validation.py             # Pydantic AsteroidRecord contract
    transform.py              # Pandas cleaning + Pydantic validation -> CSV
    load.py                   # SQLite loading, index creation, verification
    stats_engine.py           # Descriptive stats, IQR outliers, yearly summaries
    eda.py                    # JSON report, findings text, Matplotlib/Seaborn plots
    retry.py                  # Exponential-backoff retry decorator
    logging_config.py         # Structured console/file logging
    requirements.txt
    data/
        raw/
            extract_all.py    # Paginated NASA/JPL CAD API extraction
            verify_data.py    # Raw dataset/Pydantic verification
            asteroids_raw.json
        processed/
            asteroids_clean.csv
            analysis_report.json
            eda_findings.txt
        database/
            cosmicwatch.db
        visualizations/       # 7 generated PNG charts
    tests/                    # Config, retry, validation, transform, load, EDA, extraction tests
db/
    cosmicwatch.db            # Dashboard copy (synced)
    asteroids_clean.csv       # Dashboard fallback copy (synced)
public/data/report.json       # Dashboard copy of EDA report
scripts/sync-data.sh          # Verified sync of pipeline outputs into dashboard
src/                          # Next.js + React + TypeScript dashboard
```

## Docker

```bash
docker compose up --build cosmicwatch   # dashboard on http://localhost:3000
docker compose run --rm pipeline        # run extract -> transform -> load -> EDA
```

The image uses `node:24-slim` for both build and runtime (matching glibc for native `better-sqlite3`) and installs the Python pipeline dependencies in a virtual environment. `.dockerignore` keeps secrets, `.venv`, `node_modules`, build caches and logs out of the build context.

## Credits

Data: NASA/JPL Solar System Dynamics — SBDB Close-Approach Data API (`cad.api`).

CosmicWatch is an educational data engineering and analytics project. It is not affiliated with NASA or JPL.

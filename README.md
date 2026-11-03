# CosmicWatch — Near-Earth Object Intelligence System

A premium dark-mode analytics dashboard for **near-Earth asteroid close approaches (2024–2025)**,
built on top of the existing CosmicWatch Python ETL/EDA pipeline and the
[NASA/JPL SBDB Close-Approach Data API](https://ssd-api.jpl.nasa.gov/cad.api).

> **This is a historical dataset, not live tracking.** No collision predictions or impact-risk
> assessments are made anywhere in this project.

## What it shows

| Page | Contents |
| --- | --- |
| **Overview** | 5 KPI cards, yearly approaches chart, distance & velocity histograms, interactive distance-vs-velocity scatter (Pearson r), closest/fastest record highlights |
| **Distance Analysis** | Distance statistics, histogram, yearly comparison, Top-10 closest table, year + distance-range filters |
| **Velocity Analysis** | Velocity statistics, distribution, yearly comparison, boxplot (overall + per year), IQR outlier analysis (85 outliers), Top-10 fastest |
| **Correlation Analysis** | 6-variable Pearson heatmap, distance × velocity headline statistic with plain-language interpretation, interactive scatter |
| **Asteroid Explorer** | Full 3,457-record table: search, year/distance/velocity filters, sorting, pagination, detail modal, CSV export |
| **Data Quality** | Validation results, missing-value profile, column information, full data dictionary |
| **About Project** | ETL pipeline architecture diagram and stage-by-stage explanation |

Every KPI, chart and statistic is **computed at runtime from the actual `asteroid_approaches`
SQLite table** — nothing is hardcoded. Missing diameters are shown as “Not measured”, never as zero.

## Architecture

```
Python ETL (unchanged)                     Dashboard (this app)
──────────────────────                     ─────────────────────
extract_all.py → asteroids_raw.json
transform.py   → asteroids_clean.csv
load.py        → data/database/cosmicwatch.db
                        │
                        ▼  (read-only)
              src/lib/cw/db.ts  →  /api/data  →  React UI (Next.js 16 + TypeScript
                                                 + Tailwind 4 + Recharts + shadcn/ui)
```

The dashboard reads the SQLite file produced by the existing pipeline. If the database file is
missing, it falls back to the processed CSV (`db/asteroids_clean.csv`).

## Requirements

- **Node.js ≥ 20** (or Bun ≥ 1.1)
- npm / bun
- The dataset files (already included): `db/cosmicwatch.db`, `db/asteroids_clean.csv`

## Launch instructions

```bash
# 1. Install dependencies
npm install        # or: bun install

# 2. Start the dev server
npm run dev        # or: bun run dev

# 3. Open the dashboard
#    http://localhost:3000
```

Production build:

```bash
npm run build
npm start
```

## Data pipeline (existing Python project — unchanged)

To regenerate the dataset from scratch:

```bash
cd cosmicwatch          # the original ETL project
pip install pandas requests matplotlib seaborn
python data/raw/extract_all.py   # 1. batch-extract from NASA/JPL CAD API
python transform.py              # 2. clean, validate, export CSV
python load.py                   # 3. load into SQLite (cosmicwatch.db)
python query_database.py         # 4. SQL analysis
python eda.py                    # 5. EDA + static visualizations
```

Then copy `data/database/cosmicwatch.db` (and optionally
`data/processed/asteroids_clean.csv`) into this app's `db/` folder.

## Dataset facts (verified from the loaded records)

- **3,457** close approaches · **1,659** in 2024 · **1,798** in 2025
- Mean distance **0.020394 AU** · median **0.017976 AU** · window 0–0.05 AU
- Mean relative velocity **10.695 km/s** · max **39.895 km/s** (2024 WS1)
- Closest approach: **2025 UC11** at **0.000044 AU** (≈ 0.02 lunar distances)
- Pearson r (distance × velocity) = **−0.048227** — negligible linear association
- **85** statistical velocity outliers (1.5 × IQR rule, *not* hazard classifications)
- **9** records with measured diameters · **3,448** without (unavailable ≠ zero)

## Project layout

```
db/                          cosmicwatch.db + fallback CSV (your dataset)
src/lib/cw/db.ts             SQLite/CSV data access (server-only)
src/lib/cw/stats.ts          statistics: mean/median/quantiles/Pearson/histogram/IQR/CSV
src/app/api/data/route.ts    GET /api/data — records + metadata
src/components/cw/           shell, store, charts, UI primitives
src/components/cw/views/     one module per dashboard page
```

## Credits

Data: NASA/JPL Solar System Dynamics — SBDB Close-Approach Data API (cad.api).
CosmicWatch is an educational analytics project; it is not affiliated with NASA or JPL.

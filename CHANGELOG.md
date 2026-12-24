# Changelog

All notable changes to CosmicWatch are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Structured logging for Python pipeline (`logging_config.py`) replacing `print()` calls
- Configuration management via environment variables (`config.py`), loading `.env` from the repository root and supporting an optional `NASA_API_KEY`
- Retry logic with exponential backoff for API calls (`retry.py`)
- Pagination support in `extract_all.py` using `limit-from` parameter
- Pytest coverage for config, retry, validation, transform, load, EDA statistics/plots, and extraction pagination (29 tests)
- `.loading.tsx` / `error.tsx` Next.js special files
- Static `/api/data` endpoint returning the full dataset for dashboard fallback loads
- Restored Matplotlib/Seaborn EDA plots and regenerated `eda_findings.txt`
- Verified data sync (`scripts/sync-data.sh`) and `.dockerignore`

### Fixed
- `extract_all.py` now runs directly from the repository root (`ModuleNotFoundError: config` fixed)
- `transform.py` no longer executes on import, logs `df.info()` correctly, and strips whitespace from designation/full name fields
- Pydantic validation now rejects non-positive optional measurements, non-finite floats, and extra fields
- `load.py` verifies the SQLite `idx_asteroid_cd` index and works as an importable module
- Dashboard fallback `/api/data` returns the full dataset instead of only the first 100 records
- Dashboard CSV/SQLite loader handles null strings and quoted CSV values safely
- Removed stale template artifacts (`db/custom.db`, Prisma files, unused scripts/UI components) and unused dependencies

### Changed
- `transform.py`, `load.py`, `eda.py`: modular functions plus `main()` entrypoints, structured logging
- `stats_engine.py`: typed, JSON-native summary statistics, IQR outliers, and yearly aggregates
- Dashboard package uses npm (`package-lock.json`) consistently and runs `tsc --noEmit` in CI
- Docker build uses `node:24-slim` with npm and a shared glibc base for native SQLite bindings
- Refreshed README, TODO, IMPROVEMENTS, CONTRIBUTING, and pipeline output artifacts

### Removed
- Duplicate legacy scripts (`extract.py`, `check_total.py`, `transform_utils.py`, `query_database.py`), duplicate CSV, old raw plot folder, `StatsDashboard.tsx`, Prisma schema/client, root template tests, `tsconfig.tsbuildinfo`, `bun.lock`, `.eslintignore`

## [0.2.1] - 2026-12-15

### Added
- Initial project structure with Next.js dashboard and Python ETL pipeline
- 3,461 near-Earth asteroid close-approach records (2024–2025)
- Dashboard views: Overview, 3D Intelligence, Distance, Velocity, Correlation, Explorer, Data Quality, About
- SQLite database and CSV data files included

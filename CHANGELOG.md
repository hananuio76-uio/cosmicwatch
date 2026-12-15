# Changelog

All notable changes to CosmicWatch are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Structured logging for Python pipeline (`logging_config.py`) replacing `print()` calls
- Configuration management via environment variables (`config.py`)
- Retry logic with exponential backoff for API calls (`retry.py`)
- Pagination support in `extract_all.py` using `limit-from` parameter
- Pytest unit tests for validation, config, and retry modules
- `loading.tsx` and `error.tsx` Next.js special files
- Pagination on `/api/data` endpoint (`page`, `pageSize` query params)
- Prisma schema updated with `AsteroidApproach` model (replaced boilerplate User/Post)
- `.gitignore`, `LICENSE`, `.env.example`, `CONTRIBUTING.md`
- `.vscode/extensions.json` with recommended extensions
- `Dockerfile` and `docker-compose.yml`
- GitHub Actions CI/CD pipeline
- `__init__.py` files making the Python pipeline a proper package

### Fixed
- `verify_data.py` import path now correctly resolves `validation.py`

### Changed
- `transform.py`, `load.py`, `eda.py`: replaced `print()` with structured logging
- `extract.py`, `extract_all.py`: use config + retry + pagination

## [0.2.1] - 2026-12-15

### Added
- Initial project structure with Next.js dashboard and Python ETL pipeline
- 3,461 near-Earth asteroid close-approach records (2024–2025)
- Dashboard views: Overview, 3D Intelligence, Distance, Velocity, Correlation, Explorer, Data Quality, About
- SQLite database and CSV data files included

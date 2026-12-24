# Contributing to CosmicWatch

Thank you for your interest in contributing to CosmicWatch — the Near-Earth
Asteroid Close Approach ETL and EDA pipeline.

## Getting Started

### Prerequisites

- Node.js 24+ and npm
- Python 3.11+

### Installation

```bash
git clone https://github.com/hananuio76-uio/cosmicwatch.git
cd cosmicwatch

cp .env.example .env              # add optional NASA_API_KEY if your endpoint needs one
npm install
python3 -m venv .venv
.venv/bin/pip install -r cosmicwatch_pipeline/requirements.txt
```

### Running the Dashboard

```bash
npm run dev
# Open http://localhost:3000
```

### Running the Python Pipeline

```bash
# From the project root
.venv/bin/python cosmicwatch_pipeline/data/raw/extract_all.py   # Extract from NASA/JPL CAD API
.venv/bin/python cosmicwatch_pipeline/data/raw/verify_data.py   # Verify raw data contract
.venv/bin/python cosmicwatch_pipeline/transform.py              # Clean with pandas + Pydantic validation
.venv/bin/python cosmicwatch_pipeline/load.py                   # Load into SQLite
.venv/bin/python cosmicwatch_pipeline/eda.py                    # Report, findings and charts
npm run sync:data                                               # Copy outputs into the dashboard
```

## Project Structure

```
cosmicwatch/
├── cosmicwatch_pipeline/       # Python ETL/EDA pipeline
│   ├── config.py               # Environment-loaded configuration
│   ├── data/raw/extract_all.py # API extraction orchestrator
│   ├── data/raw/verify_data.py # Raw dataset verification
│   ├── transform.py            # Pandas cleaning + Pydantic validation
│   ├── validation.py           # Pydantic schema
│   ├── load.py                 # SQLite loading + verification
│   ├── eda.py                  # EDA report, findings and plots
│   ├── stats_engine.py         # Statistics helpers
│   ├── logging_config.py       # Structured logging
│   ├── requirements.txt
│   ├── tests/                  # Pytest suite
│   └── data/                   # Raw, processed, database and plot outputs
├── db/                         # Synced SQLite + CSV for the dashboard
├── scripts/sync-data.sh        # Verified pipeline-to-dashboard sync
├── src/                        # Next.js dashboard
├── Dockerfile
├── docker-compose.yml
└── .github/workflows/ci.yml
```

## How to Contribute

1. **Fork** the repository and create a feature branch from `main`.
2. **Make your changes** following the conventions below.
3. **Test** your changes:
   - Python: `.venv/bin/python -m pytest cosmicwatch_pipeline/tests -q`
   - Dashboard: `npm run lint`, `npm run typecheck`, `npm run build`
4. **Commit** with a clear conventional message (e.g. `feat: add retry logic to API extraction`).
5. **Open a pull request** against `main`.

## Coding Conventions

### Python

- Use structured logging (`logging_config.get_logger`) rather than `print()` in pipeline stages.
- Public functions should have type hints.
- Pydantic models define data contracts — validate at the boundary.
- Follow PEP 8 formatting.

### TypeScript / React

- Use Server Components by default; mark interactive components `"use client"`.
- Use Tailwind CSS classes via `cn()` from `@/lib/utils`.
- Follow shadcn/ui component patterns in `src/components/ui/`.
- Keep TypeScript `strict: true`; avoid `any` unless unavoidable.

### Commits

Use conventional commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.

## Reporting Issues

Open an issue on GitHub with a clear title and description, reproduction steps, expected vs actual behavior, and your environment (Node.js version, Python version, OS).

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

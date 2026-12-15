# Contributing to CosmicWatch

Thank you for your interest in contributing to CosmicWatch — the Near-Earth
Asteroid Close Approach ETL and EDA pipeline.

## Getting Started

### Prerequisites

- Node.js ≥ 20 (or Bun ≥ 1.1)
- Python 3.10+
- npm

### Installation

```bash
# Clone the repository
git clone https://github.com/hananuio76-uio/cosmicwatch.git
cd cosmicwatch

# Install dashboard dependencies
npm install

# Install Python pipeline dependencies
pip install -r cosmicwatch_pipeline/requirements.txt
```

### Running the Dashboard

```bash
npm run dev
# Open http://localhost:3000
```

### Running the Python Pipeline

```bash
# From the project root
python cosmicwatch_pipeline/data/raw/extract_all.py   # Extract from NASA/JPL API
python cosmicwatch_pipeline/transform.py              # Clean & validate
python cosmicwatch_pipeline/load.py                   # Load into SQLite
python cosmicwatch_pipeline/eda.py                    # Exploratory analysis
```

## Project Structure

```
cosmicwatch/
├── cosmicwatch_pipeline/   # Python ETL/EDA pipeline
│   ├── extract_all.py      # API extraction orchestrator
│   ├── transform.py        # Cleaning + Pydantic validation
│   ├── load.py             # SQLite loading
│   ├── eda.py              # Exploratory data analysis + visualisations
│   ├── validation.py       # Pydantic schemas
│   ├── logging_config.py   # Structured logging
│   └── data/               # Raw, processed, and database outputs
├── db/                     # Dashboard SQLite + CSV data
├── prisma/                 # Prisma schema
├── src/                    # Next.js dashboard
│   ├── app/                # App Router pages + API routes
│   ├── components/         # React components (shadcn/ui + custom)
│   └── lib/                # Utilities, DB client, types, stats
├── tests/                  # Build/runtime tests
└── .vscode/                # VS Code configuration
```

## How to Contribute

1. **Fork** the repository and create a feature branch from `main`.
2. **Make your changes** following the coding conventions below.
3. **Test** your changes:
   - Python: run `python -m pytest cosmicwatch_pipeline/`
   - Next.js: run `npm run lint` and `npm run build`
4. **Commit** with a clear, conventional message (e.g. `feat: add retry logic to API extraction`).
5. **Open a pull request** against `main`.

## Coding Conventions

### Python

- Use structured logging (`logging_config.get_logger`) instead of `print()`.
- All public functions should have type hints.
- Pydantic models define data contracts — validate at the boundary.
- Follow PEP 8 formatting.

### TypeScript / React

- Use Server Components by default; mark interactive components `"use client"`.
- Use Tailwind CSS classes via `cn()` utility from `@/lib/utils`.
- Follow shadcn/ui component patterns in `src/components/ui/`.
- Keep TypeScript `strict: true` — no `any` unless unavoidable.

### Commits

Use conventional commits: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.

## Reporting Issues

If you find a bug or have a feature request, open an issue on GitHub with:
- A clear title and description
- Steps to reproduce (for bugs)
- Expected vs actual behavior
- Your environment (Node.js version, Python version, OS)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
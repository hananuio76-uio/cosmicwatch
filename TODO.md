# CosmicWatch Improvement Roadmap

## Phase 1: Pipeline Reliability
- [ ] Refactor `eda.py` into a modular library (`stats_engine.py`).
- [ ] Standardize output: Replace `eda_findings.txt` with `analysis_report.json`.
- [ ] Implement data contract: Create `schema/asteroid.json` for shared Pydantic/TypeScript types.

## Phase 2: Orchestration & Automation
- [x] Create `scripts/sync-data.sh`.
- [ ] Update `package.json` to include `"sync:data"` script.
- [ ] Integrate CI/CD: Ensure database integrity check runs before dashboard deployment.

## Phase 3: Web App Enhancements
- [ ] Decouple plot generation: Remove PNG generation from Python; move to React/Recharts.
- [ ] Observability: Create `/api/data/status` endpoint to report data freshness.
- [ ] UI/UX: Use `shadcn/ui` to build a dedicated "Data Quality Dashboard" page.


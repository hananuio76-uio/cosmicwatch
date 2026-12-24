# CosmicWatch Improvement Roadmap

## Completed
- [x] Modularize `transform.py` into load/clean/validate/run functions and fix the `df.info()` logging bug.
- [x] Enforce Pydantic constraints for optional numeric fields, finite values, whitespace trimming, and extra fields.
- [x] Refactor `extract_all.py` for direct script execution, a shared `requests.Session`, optional `NASA_API_KEY`, and testable pagination.
- [x] Standardize outputs: `analysis_report.json`, `eda_findings.txt`, and seven Matplotlib/Seaborn plots.
- [x] Refactor `load.py` with index verification and dedicated tests.
- [x] Add tests for transform, validation, load, statistics, EDA, and extraction.
- [x] Make `scripts/sync-data.sh` path-independent, fail-fast, and copy-verified.
- [x] Add CI checks for raw data verification, typecheck, and data-sync freshness.
- [x] Clean stale template files, duplicated artifacts, unused dependencies, and stale docs.

## Next
- [ ] Add a `/data-quality` page that renders `analysis_report.json` directly from the dashboard.
- [ ] Add end-to-end pipeline smoke test against a mocked CAD API.
- [ ] Pin Python dependency versions for fully reproducible environments.
- [ ] Add deployment workflow once the target hosting environment is confirmed.

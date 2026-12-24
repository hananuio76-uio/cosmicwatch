# CosmicWatch Improvements

## Completed
- [x] Modularize `transform.py` (load, clean, validate, run) while keeping pandas cleaning and Pydantic validation separate.
- [x] Normalize invalid optional values to `null`; missing diameters are never converted to zero.
- [x] Strip whitespace from designations and full names during validation.
- [x] Improve `extract_all.py`: direct execution from repository root, persistent `requests.Session`, optional API key, clear errors, testable pagination.
- [x] Modularize `eda.py`: report generation, findings text, and Matplotlib/Seaborn visualization functions.
- [x] Add load verification for the date index and duplicate/invalid essential checks.
- [x] Update `README.md`, `TODO.md`, `CHANGELOG.md`, and `CONTRIBUTING.md`.
- [x] Remove duplicated scripts/artifacts and unused starter-template code/dependencies.

## Follow-ups
- [ ] Pin Python requirements to tested versions.
- [ ] Add a mocked end-to-end extraction -> SQLite smoke test in CI.

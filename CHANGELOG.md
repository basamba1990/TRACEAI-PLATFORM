# TRACEAI — CHANGELOG

## 2026-12-20 — Phase 1.1

- Fixed manifest source-overwrite vulnerability for identical, resolved and symbolic-link paths.
- Added explicit `degC` unit contract with distinct missing/invalid statuses.
- Added empty-dataset, duplicate-header, extra-column, malformed-row, invalid-encoding, non-finite-number and reproducibility coverage.
- Centralized software version at `traceai.version.__version__` and preserved manifest schema version `0.1.0` for historical compatibility.
- Executed a clean virtual-environment test run: 15 tests passed.
- Executed CLI smoke and same-path rejection checks.

## 2026-12-19 — Foundation

- Integrated the supplied non-metrological foundation archive.
- Fixed an initial literal `\\n` syntax defect in `src/traceai/__init__.py`.
- Added conservative CSV structural validation and initial tests.

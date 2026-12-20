# TRACEAI implementation status

**Version:** 0.2.0 foundation
**Status:** Phase 1.1 corrections implemented and tested
**Metrology:** NOT_EVALUATED; approval gates remain open

## Implemented and tested

- SHA-256 source hashing and source preservation.
- Refusal to write a manifest when output equals, resolves to, or aliases the source through a symbolic link.
- Versioned JSON evidence manifest.
- Single software-version source of truth (`traceai.version.__version__`).
- Explicit temperature-unit contract: only `degC` is accepted; missing and unknown units are distinct.
- Empty CSV detection.
- CSV checks for repeated/extra columns, malformed rows, missing fields, invalid encoding, non-finite numeric values, invalid timestamps and duplicate records.
- CLI and unit tests.

## Deliberately not implemented

- Calibration corrections.
- Measurement uncertainty or covariance calculations.
- Coverage factors.
- Temperature tolerances or guard bands.
- PASS/FAIL conformity decisions.
- Experimental validation, certification, API, UI or deployment.

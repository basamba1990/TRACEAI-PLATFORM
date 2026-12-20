# TRACEAI implementation status

**Version:** 0.2.0 foundation
**Status:** Phase 1.1 corrections implemented and tested; Phase 2 documentation prepared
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

## Phase 2 documentation prepared

- Added six proposal documents under `docs/phase2/` covering the temperature experiment protocol, measurement model, uncertainty model, decision rule, data contract and independent review questions.
- The documents are sourced to official BIPM/JCGM, ILAC, ISO and NIST pages and explicitly distinguish documented facts, TRACEAI proposals, unknowns, review items and approvals.
- No metrology calculation, calibration correction, coverage factor, tolerance, guard band or PASS/FAIL decision was implemented.

## Deliberately not implemented

- Calibration corrections.
- Measurement uncertainty or covariance calculations.
- Coverage factors.
- Temperature tolerances or guard bands.
- PASS/FAIL conformity decisions.
- Experimental validation, certification, API, UI or deployment.

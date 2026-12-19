# TRACEAI — DECISIONS

## D-001 — Non-metrological boundary
The current implementation may capture integrity, provenance and structural validation, but must not calculate uncertainty, corrections, tolerances or conformity decisions before approval gates are closed.

## D-002 — Explicit unit declaration
CSV validation returns `INCONCLUSIVE` when the temperature unit is not explicitly declared. No unit or timezone is inferred.

## D-003 — Safe metrology status
A structurally valid input remains `NOT_EVALUATED` for metrology. Software execution is not treated as experimental or metrological validation.

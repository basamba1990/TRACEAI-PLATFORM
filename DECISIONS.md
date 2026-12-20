# TRACEAI — DECISIONS

## D-001 — Non-metrological boundary
The current implementation may capture integrity, provenance and structural validation, but must not calculate uncertainty, corrections, tolerances or conformity decisions before approval gates are closed.

## D-002 — Explicit unit declaration
The provisional data contract accepts only the explicitly named `degC` unit. No unit conversion or unknown-unit inference is performed. This is a software input contract, not a metrological approval.

## D-003 — Safe metrology status
A structurally valid input remains `NOT_EVALUATED` for metrology. Software execution is not treated as experimental or metrological validation.

## D-004 — Source protection before output creation
`write_manifest` checks identical paths, resolved aliases and existing symbolic-link aliases before creating parent directories or writing output. Source bytes must remain unchanged on every conflict path.

## D-005 — Version separation
Software version is `0.2.0` from `traceai.version.__version__`. Manifest schema remains `traceai.evidence-manifest/0.1.0` and is not silently rewritten for historical artifacts. Technical-document versions remain in their respective documents.

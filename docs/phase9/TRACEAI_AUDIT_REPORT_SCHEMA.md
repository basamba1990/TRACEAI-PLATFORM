# TRACEAI — Audit Report Schema (Phase 9)

The prototype report uses `traceai.independent-audit-report/0.1.0` and contains `auditor`, `overall`, `findings`, and `limitations`. Each finding has a `check`, `status`, and optional observed/expected values and note.

Allowed conclusion statuses are:

- `CONFIRMED`: confirmed by the defined control only; not a certification.
- `DISCREPANCY_FOUND`: an observed divergence or failed control.
- `INSUFFICIENT_EVIDENCE`: the received evidence cannot support the control.
- `NOT_REPRODUCIBLE`: the protocol cannot reproduce the result.
- `NOT_EVALUATED`: the control was not performed.

A status must never be upgraded because evidence is absent.

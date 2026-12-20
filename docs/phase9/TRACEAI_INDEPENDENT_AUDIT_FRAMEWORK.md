# TRACEAI — Independent Audit Framework (Phase 9)

## Purpose

TRACEAI produces evidence packages; it must not be the sole judge of its own results. This framework defines an independent examination by a separate verifier that receives the package, the applicable specification, and the declared limits.

## Five audit levels

1. **Data:** origin, integrity, completeness, units, timestamps, and traceability.
2. **Calculations:** formulas, parameters, implementation, edge cases, and independent reproduction.
3. **Models:** assumptions, validity domain, training/test data, metrics, and limitations.
4. **Platform:** architecture, permissions, logging, error handling, security, and tests.
5. **Conclusions:** evidence-to-conclusion correspondence, explicit assumptions, unresolved uncertainty, missing information, and interpretation risk.

The Phase 9 prototype implements only a narrow package-integrity slice of these levels. Unimplemented levels remain `NOT_EVALUATED` or `INSUFFICIENT_EVIDENCE`; no certification or metrological conclusion is made.

## Independence conditions

The reviewer must have authorized source access, the governing specification, a distinct verification method where practical, documented shared tools, conflict-of-interest declarations, retained audit outputs, and a right to challenge conclusions. Reusing exactly the producer's code is not sufficient evidence of independence.

# TRACEAI — METROLOGY GAP ANALYSIS

**Document ID:** TRACEAI-GAP-001  
**Version:** 1.0.0  
**Date:** 2026-12-19  
**Status:** OPEN — working analysis; not metrologically approved  
**Scope:** Temperature Evidence V1

## 1. Purpose

This register identifies unresolved questions between the Phase 1 specification and an implementable, defensible temperature-measurement workflow. It is a control document, not an approval or validation certificate.

## 2. Gap register

| ID | Topic | Current evidence | Required resolution / evidence | Approval role | Status | Blocks |
|---|---|---|---|---|---|---|
| GAP-001 | Measurand | Not defined for a real setup | Define quantity, object/medium, location, time basis, operating conditions and procedure | Metrology reviewer + experiment owner | OPEN | Measurement model |
| GAP-002 | Reference correction | Certificate correction treatment unspecified | Define correction use, interpolation domain, sign convention, validity and uncertainty | Metrology reviewer | OPEN | Corrected comparison |
| GAP-003 | DUT correction | Treatment of DUT correction unspecified | Define whether V1 evaluates indication difference, corrected error or another quantity | Metrology reviewer | OPEN | Result meaning |
| GAP-004 | Experimental design | Simultaneity, placement and stabilization are questions only | Approve setup, acquisition sequence, stabilization, sampling, repeats and environmental records | Experiment owner + metrology reviewer | OPEN | Protocol/data schema |
| GAP-005 | Uncertainty model | Candidate sources listed, not selected | Define measurement function, inputs, sensitivity coefficients, Type A/B evaluations, distributions and units | Metrology reviewer | OPEN | Uncertainty engine |
| GAP-006 | Correlations | Covariance acknowledged but no model/data | Identify shared influences and justify covariance assumptions | Metrology reviewer | OPEN | Combined uncertainty |
| GAP-007 | Coverage | U = k·uc mentioned; k not selected | Define coverage objective and method for selecting k, including distribution/DoF treatment where relevant | Metrology reviewer | OPEN | Expanded uncertainty |
| GAP-008 | Tolerance | No approved limits | Identify authoritative specification, range, boundary inclusivity and applicability | Specification owner | OPEN | Conformity assessment |
| GAP-009 | Decision rule | Three states described conceptually | Agree rule before testing; define acceptance/rejection zones, guard band and risk treatment | Customer + metrology reviewer | OPEN | PASS/FAIL |
| GAP-010 | Independent verification | Recalculation required; method unspecified | Define independent algorithm, input identity, numerical comparison and mismatch handling | Technical + metrology reviewer | OPEN | Verified package |
| GAP-011 | Input contract | CSV concept only | Freeze columns, units, decimal conventions, encoding, timestamps/time zone, nulls and versioning | Product + experiment owner | OPEN | CSV parser |
| GAP-012 | Instrument evidence | Metadata fields listed | Define accepted evidence, certificate status/scope checks and manual-review states | Metrology reviewer | OPEN | Evidence sufficiency |
| GAP-013 | Rounding | Not specified | Define internal precision, display rounding and whether comparison occurs before rounding | Metrology reviewer | OPEN | Reproducibility |
| GAP-014 | Test/reference data | No approved dataset supplied | Create labelled synthetic software fixtures; separately obtain authorized experimental data | Product + data owner | OPEN | Validation claims |
| GAP-015 | Retention/security | Local-first proposed; policy pending | Define access, retention, backup, audit and signature requirements | Security + product owner | OPEN | Operational pilot |
| GAP-016 | Reuse/IP | IMT candidate; SciProof not inspected | Review exact commits, licenses and component boundaries; locate SciProof or document exclusion | Technical owner | OPEN | Code reuse |
| GAP-017 | Independent review | Reviewer/approval record absent | Record competence, scope, comments, disposition and dated approval | Project owner | OPEN | Metrology gate |

## 3. Status definitions

- `OPEN`: unresolved; no approval implied.
- `UNDER_REVIEW`: evidence being examined; no approval implied.
- `APPROVED`: explicit approval recorded with reviewer, date, scope and evidence.
- `REJECTED`: reviewed and not accepted; corrective action required.
- `NOT_APPLICABLE`: justified with documented rationale and reviewer.

## 4. Implementation boundary

### Allowed now
- Preserve source files without changing their bytes.
- Compute SHA-256 and record file size/software version.
- Create provenance/evidence manifests distinguishing observed facts from declarations.
- Validate file readability and produce explicit errors.
- Test hashing, manifest determinism and source preservation.

### Blocked pending approval
- Apply calibration corrections.
- Calculate metrological error or uncertainty.
- Assume uncertainty contributions are independent or zero.
- Select a coverage factor.
- Define tolerances or guard bands.
- Produce PASS or FAIL conformity decisions.
- Claim calibration validity, metrological traceability, ISO/IEC 17025 conformity, accreditation or certification.

The prototype must return `NOT_EVALUATED` for metrological conclusions until the approved model and decision rule are implemented.

## 5. Approval gates

- **GATE-M1 — Measurement model:** GAP-001 to GAP-004 resolved and approved.
- **GATE-M2 — Uncertainty:** GAP-005 to GAP-007 and GAP-013 resolved and approved.
- **GATE-M3 — Conformity decision:** GAP-008 and GAP-009 resolved and approved.
- **GATE-M4 — Evidence and verification:** GAP-010 to GAP-012 and GAP-014 to GAP-017 resolved or explicitly dispositioned.

## 6. Approval record

No metrological approval is recorded in this version.

| Role | Name | Scope | Decision | Date | Evidence |
|---|---|---|---|---|---|
| Metrology reviewer | Not assigned | Model, uncertainty, decision rule | PENDING | — | — |
| Experiment/data owner | Not assigned | Protocol and data rights | PENDING | — | — |
| Technical reviewer | Not assigned | Independent implementation | PENDING | — | — |

## 7. Change control

Changes to the measurand, instruments, correction model, uncertainty model, tolerance or decision rule require a new versioned protocol and execution. Prior evidence must remain reproducible against its original versions.

## 8. Phase 1.1 implementation disposition

The Phase 1.1 code changes address software integrity and input-validation controls only. GAP-001 through GAP-017 remain `OPEN` or `PENDING`; no metrological approval is implied by the tests. The accepted `degC` value is a provisional parser contract and is not a statement that the experimental protocol, measurand or unit conversion policy has been approved.

## 9. Phase 2 preparation disposition

The six documents in `docs/phase2/` prepare proposals and review questions for the temperature experiment. They do not resolve or approve GAP-001 through GAP-017. In particular, no experimental value, certificate, tolerance, coverage factor, independence assumption, metrological calculation or PASS/FAIL rule has been introduced. The approval record remains unchanged.

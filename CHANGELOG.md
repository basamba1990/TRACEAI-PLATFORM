# TRACEAI — CHANGELOG

## 2026-12-20 — Phase 7 (prototype d’échange local)

- Ajout d’un producteur ZIP et vérificateur hors ligne basé sur JSON/RO-Crate 1.1 profilé et SHA-256.
- Ajout du CLI `traceai-package`, des tests d’altération/incomplétude et de sept documents Phase 7, dont une comparaison sourcée.
- Suite complète observée : 45 tests réussis; smoke test synthétique `RECORDED` puis `VERIFIED`.
- Aucune signature, identité/authenticité ni validité scientifique revendiquée.


## 2026-12-20 — Phase 6 (prototype local)

- Ajout du prototype d’assurance d’agent local, de ses tests et de sept documents Phase 6.
- 37 tests observés réussis ; démo avec fixture synthétique, 13 événements, somme 5 et chaîne conservée vérifiée.
- Pas de preuve d’exhaustivité ni de déploiement/certification revendiqués.


## 2026-12-20 — Phase 5 initial AI assurance tranche

- Added a minimal AI evidence contract with explicit synthetic train/validation/test splits and model artifact integrity checks.
- Kept integrity, provenance, reproducibility, evaluation quality and limitations/risks as separate technical axes.
- Added seven Phase 5 documents and four synthetic tests; no model quality or reliability claim was introduced.

## 2026-12-20 — Phase 4 initial scientific extension

- Added a parameterized analytical 1D thermal benchmark for development and reproducibility studies.
- Recorded the five scientific verification dimensions separately and kept each at `NOT_EVALUATED`.
- Added five Phase 4 documents; no CFD platform, experimental validation or physical claim was introduced.

## 2026-12-20 — Phase 3 initial verification tranche

- Added modular independent technical verification for manifest structure, provenance, SHA-256 and version consistency.
- Added canonical comparison scaffolding and the `traceai-verify` CLI.
- Added synthetic tests and documented independence limitations; no metrology calculation or PASS/FAIL decision was added.

## 2026-12-20 — Phase 2 preparation

- Added six sourced Markdown documents under `docs/phase2/` for the temperature experiment protocol, measurement model, uncertainty model, decision rule, data contract and independent review.
- Recorded official BIPM/JCGM, ILAC, ISO and NIST references without claiming validation, accreditation, certification or ISO/IEC 17025 conformity.
- Kept all metrology approval gates open; no calculations, tolerances, coverage factors or PASS/FAIL decisions were added.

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

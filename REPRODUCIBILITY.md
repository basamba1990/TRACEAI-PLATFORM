# TRACEAI — REPRODUCIBILITY

## Repository state

- Repository: `basamba1990/TRACEAI-PLATFORM`
- Phase 1.1 baseline commit: `e5278a6`
- Branch: `main`
- Working tree before changes: clean and synchronized with `origin/main`

## Clean installation

```bash
python3 -m venv /tmp/traceai_phase11_venv
. /tmp/traceai_phase11_venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
```

Observed result: `15 passed in 0.06s`.

## CLI smoke test

```bash
traceai-evidence /tmp/traceai_phase11_cli/SYNTHETIC.csv --output /tmp/traceai_phase11_cli/manifest.json
```

Observed source SHA-256:

```text
6fc56fb541f1eb73f95068e91c71c890f5d7202526f182bd2b994c72fcc4c4ae
```

The same source/output path was rejected with CLI exit code `2`; the source bytes remained identical. The source is read in binary mode for hashing and is not modified.

## Phase 2 documentation boundary

The Phase 2 preparation adds Markdown documentation only. Reproducing the documentation commit does not execute an experiment and does not enable metrology calculations or PASS/FAIL decisions. The six documents under `docs/phase2/` remain proposals pending technical and independent review.

## Phase 3 verification

The initial verifier is exercised with synthetic fixtures by the same `python3 -m pytest -q` command. The `traceai-verify` command reads a manifest and source without modifying either file.

## Phase 4 analytical benchmark

The benchmark is evaluated by synthetic unit tests for both boundary values and the midpoint. Its parameters are serialized by `ThermalBenchmark1D.specification()`. This is a mathematical development reference, not an experimental or physical validation.

## Phase 5 AI evidence

The AI assurance tests use synthetic fixtures, explicitly separate train/validation/test metadata and a temporary placeholder artifact. The artifact hash is recomputed before comparison. No training or evaluation run is reproduced, and no model-quality conclusion is emitted.

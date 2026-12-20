# TRACEAI — REPRODUCIBILITY

## Repository state

- Repository: `basamba1990/TRACEAI-PLATFORM`
- Initial commit for Phase 1.1: `8ddc2ef`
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

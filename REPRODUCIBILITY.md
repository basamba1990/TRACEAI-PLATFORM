# TRACEAI — REPRODUCIBILITY

## Repository state

- Repository: `basamba1990/TRACEAI-PLATFORM`
- Starting commit: `efc7c58033c4239b46560878261b35e1dcebf1cc`
- Branch: `main`
- Working tree at audit start: empty application tree

## Installation

```bash
python3 -m pip install -e ".[dev]"
```

## Tests

```bash
python3 -m pytest -q
```

Observed result: `7 passed in 0.02s`.

## CLI

```bash
traceai-evidence path/to/original.csv --output evidence/manifest.json
```

The source file is read in binary mode for hashing and is not modified. Hash equality is evidence of byte identity relative to the manifest only; it does not establish authorship, accuracy, calibration validity or conformity.

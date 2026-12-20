# TRACEAI — TEST_REPORT

Date: 2026-12-20

## Clean environment

A new virtual environment was created at `/tmp/traceai_phase11_venv`; the package was installed with:

```bash
python -m pip install -e ".[dev]"
```

## Unit and integration-style test result

```text
...............                                                          [100%]
15 passed in 0.06s
```

The tests cover SHA-256, source preservation, manifest round-trip, missing source, same/resolved/symbolic-link output conflicts, missing and invalid units, explicit `degC`, empty CSVs, repeated/extra columns, malformed rows, invalid encoding, NaN/Infinity, invalid timestamps, duplicate records and deterministic reports.

## CLI checks

A synthetic CSV was processed with `traceai-evidence`; the manifest reported software version `0.2.0`, manifest schema `traceai.evidence-manifest/0.1.0` and metrology status `NOT_EVALUATED`.

The CLI rejected a same-path source/output request with exit code `2`, and the original source hash and bytes remained unchanged.

These are software tests only. They are not experimental validation or metrological approval.

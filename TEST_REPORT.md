# TRACEAI — TEST_REPORT

Date: 2026-12-19

## Environment

- Python: 3.12
- Pytest: installed through the project development extra
- Execution: local sandbox

## Results

```text
7 passed in 0.02s
```

The seven tests cover SHA-256 hashing, source preservation, manifest round-trip, missing source handling, missing-unit inconclusive status, valid CSV structural validation with `NOT_EVALUATED` metrology status, and duplicate/invalid timestamp/numeric reporting.

## CLI smoke test

A synthetic file labelled `SYNTHETIC` was processed successfully. The generated manifest retained the source hash and returned `metrology.status = NOT_EVALUATED`.

This is a software test only. It is not experimental validation or metrological approval.

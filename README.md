# TRACEAI — implementation foundation

Local-first, non-metrological evidence infrastructure for TRACEAI V1.

## Run locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
pytest
traceai-evidence path/to/original.csv --output evidence/manifest.json
```

CSV structural validation can be used from Python:

```python
from traceai.ingestion import validate_csv
report = validate_csv("measurements.csv", declared_temperature_unit="degC")
print(report.to_dict())
```

The provisional structural contract accepts only `degC`; no conversion is performed. A structurally valid file is not a metrologically validated measurement. The implementation remains `NOT_EVALUATED` until the measurement model, uncertainty model and decision rule are formally approved.

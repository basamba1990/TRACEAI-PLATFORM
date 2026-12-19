"""Conservative CSV validation for TRACEAI; no metrological interpretation."""
from __future__ import annotations

import csv
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any

REQUIRED_COLUMNS = (
    "timestamp_utc",
    "reference_temperature_c",
    "sensor_temperature_c",
    "sensor_id",
    "reference_instrument_id",
)


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str
    row: int | None = None


@dataclass(frozen=True)
class ValidationReport:
    status: str
    source: str
    rows: int
    issues: tuple[ValidationIssue, ...]
    metrology_status: str = "NOT_EVALUATED"

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "source": self.source,
            "rows": self.rows,
            "issues": [asdict(issue) for issue in self.issues],
            "metrology_status": self.metrology_status,
        }


def _timestamp_is_valid(value: str) -> bool:
    if not value or value.endswith("Z") is False:
        return False
    try:
        datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        return False
    return True


def validate_csv(path: str | Path, *, declared_temperature_unit: str | None = None) -> ValidationReport:
    """Validate structure only; never infer units, timezone, or scientific validity."""
    source = Path(path)
    if not source.is_file():
        return ValidationReport("INVALID", str(source), 0, (ValidationIssue("MISSING_FILE", "Source file does not exist"),))
    if declared_temperature_unit is None:
        return ValidationReport("INCONCLUSIVE", str(source), 0, (ValidationIssue("MISSING_UNIT", "Temperature unit must be declared explicitly"),))
    issues: list[ValidationIssue] = []
    rows = 0
    seen: set[tuple[str, ...]] = set()
    try:
        with source.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            fields = tuple(reader.fieldnames or ())
            missing = [column for column in REQUIRED_COLUMNS if column not in fields]
            issues.extend(ValidationIssue("MISSING_COLUMN", column) for column in missing)
            if missing:
                return ValidationReport("INVALID", str(source), 0, tuple(issues))
            for row_number, row in enumerate(reader, start=2):
                rows += 1
                values = tuple((row.get(column) or "") for column in fields)
                if values in seen:
                    issues.append(ValidationIssue("DUPLICATE_RECORD", "Duplicate CSV record", row_number))
                seen.add(values)
                if not _timestamp_is_valid(row["timestamp_utc"]):
                    issues.append(ValidationIssue("INVALID_TIMESTAMP", "timestamp_utc must be an ISO-8601 UTC value ending in Z", row_number))
                for column in ("reference_temperature_c", "sensor_temperature_c"):
                    try:
                        float(row[column])
                    except (TypeError, ValueError):
                        issues.append(ValidationIssue("INVALID_NUMERIC", column, row_number))
    except (OSError, UnicodeError, csv.Error) as exc:
        issues.append(ValidationIssue("UNREADABLE_FILE", str(exc)))
        return ValidationReport("INVALID", str(source), rows, tuple(issues))
    status = "VALID_STRUCTURE" if not issues else "INVALID"
    return ValidationReport(status, str(source), rows, tuple(issues))

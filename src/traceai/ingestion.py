"""Conservative CSV validation for TRACEAI; no metrological interpretation."""
from __future__ import annotations

import csv
import math
from dataclasses import asdict, dataclass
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
ALLOWED_TEMPERATURE_UNITS = frozenset({"degC"})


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
    if not value or not value.endswith("Z"):
        return False
    try:
        datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        return False
    return True


def _unit_issue(unit: str | None) -> ValidationIssue | None:
    if unit is None or not unit.strip():
        return ValidationIssue("MISSING_UNIT", "Temperature unit must be declared explicitly")
    if unit.strip() not in ALLOWED_TEMPERATURE_UNITS:
        return ValidationIssue("INVALID_UNIT", f"Unsupported temperature unit: {unit!r}")
    return None


def validate_csv(path: str | Path, *, declared_temperature_unit: str | None = None) -> ValidationReport:
    """Validate structure only; never infer units, timezone, or scientific validity."""
    source = Path(path)
    if not source.is_file():
        return ValidationReport("INVALID", str(source), 0, (ValidationIssue("MISSING_FILE", "Source file does not exist"),))
    unit_issue = _unit_issue(declared_temperature_unit)
    if unit_issue is not None:
        return ValidationReport("INCONCLUSIVE", str(source), 0, (unit_issue,))
    issues: list[ValidationIssue] = []
    rows = 0
    seen: set[tuple[str, ...]] = set()
    try:
        with source.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            fields = tuple(reader.fieldnames or ())
            if len(fields) != len(set(fields)):
                issues.append(ValidationIssue("DUPLICATE_COLUMN", "CSV header contains repeated column names"))
            missing = [column for column in REQUIRED_COLUMNS if column not in fields]
            issues.extend(ValidationIssue("MISSING_COLUMN", column) for column in missing)
            extra = [column for column in fields if column not in REQUIRED_COLUMNS]
            issues.extend(ValidationIssue("EXTRA_COLUMN", column) for column in extra)
            if missing or len(fields) != len(set(fields)) or extra:
                return ValidationReport("INVALID", str(source), 0, tuple(issues))
            for row_number, row in enumerate(reader, start=2):
                rows += 1
                if None in row:
                    issues.append(ValidationIssue("MALFORMED_ROW", "CSV row has more fields than the header", row_number))
                    continue
                values = tuple((row.get(column) or "") for column in fields)
                if values in seen:
                    issues.append(ValidationIssue("DUPLICATE_RECORD", "Duplicate CSV record", row_number))
                seen.add(values)
                if not _timestamp_is_valid(row["timestamp_utc"]):
                    issues.append(ValidationIssue("INVALID_TIMESTAMP", "timestamp_utc must be an ISO-8601 UTC value ending in Z", row_number))
                for column in ("reference_temperature_c", "sensor_temperature_c"):
                    try:
                        value = float(row[column])
                        if not math.isfinite(value):
                            raise ValueError
                    except (TypeError, ValueError):
                        issues.append(ValidationIssue("INVALID_NUMERIC", column, row_number))
    except (OSError, UnicodeError, csv.Error) as exc:
        issues.append(ValidationIssue("UNREADABLE_FILE", str(exc)))
        return ValidationReport("INVALID", str(source), rows, tuple(issues))
    if rows == 0:
        issues.append(ValidationIssue("EMPTY_DATASET", "CSV contains headers but no measurement records"))
    status = "VALID_STRUCTURE" if not issues else ("EMPTY_DATASET" if rows == 0 else "INVALID")
    return ValidationReport(status, str(source), rows, tuple(issues))

from pathlib import Path
import pytest
from traceai.ingestion import validate_csv

HEADER = "timestamp_utc,reference_temperature_c,sensor_temperature_c,sensor_id,reference_instrument_id"


def write_csv(path: Path, content: str, encoding: str = "utf-8") -> None:
    path.write_text(content, encoding=encoding)


def row(values: str = "2026-01-01T00:00:00Z,20,20,s,r") -> str:
    return f"{HEADER}\n{values}\n"


def test_missing_and_invalid_units_are_distinct(tmp_path: Path):
    source = tmp_path / "raw.csv"
    write_csv(source, row())
    assert validate_csv(source).issues[0].code == "MISSING_UNIT"
    assert validate_csv(source, declared_temperature_unit="banana").issues[0].code == "INVALID_UNIT"
    assert validate_csv(source, declared_temperature_unit="").issues[0].code == "MISSING_UNIT"


def test_only_explicit_contract_unit_is_allowed(tmp_path: Path):
    source = tmp_path / "raw.csv"
    write_csv(source, row())
    assert validate_csv(source, declared_temperature_unit="degC").status == "VALID_STRUCTURE"
    assert validate_csv(source, declared_temperature_unit="K").status == "INCONCLUSIVE"


def test_empty_dataset_is_not_exploitable_measurement_set(tmp_path: Path):
    source = tmp_path / "empty.csv"
    write_csv(source, HEADER + "\n")
    report = validate_csv(source, declared_temperature_unit="degC")
    assert report.status == "EMPTY_DATASET"
    assert report.rows == 0
    assert report.metrology_status == "NOT_EVALUATED"


@pytest.mark.parametrize("header", [
    "timestamp_utc,timestamp_utc,reference_temperature_c,sensor_temperature_c,sensor_id,reference_instrument_id",
    HEADER + ",unexpected",
])
def test_repeated_or_extra_columns_are_rejected(tmp_path: Path, header: str):
    source = tmp_path / "raw.csv"
    write_csv(source, header + "\n2026-01-01T00:00:00Z,20,20,s,r\n")
    report = validate_csv(source, declared_temperature_unit="degC")
    assert report.status == "INVALID"
    assert any(issue.code in {"DUPLICATE_COLUMN", "EXTRA_COLUMN"} for issue in report.issues)


def test_malformed_rows_and_nonfinite_values_are_rejected(tmp_path: Path):
    source = tmp_path / "raw.csv"
    write_csv(source, row("2026-01-01T00:00:00Z,NaN,Infinity,s,r") + "2026-01-01T00:00:00Z,20,20,s,r,extra\n")
    report = validate_csv(source, declared_temperature_unit="degC")
    codes = {issue.code for issue in report.issues}
    assert {"INVALID_NUMERIC", "MALFORMED_ROW"} <= codes


def test_invalid_encoding_is_explicit(tmp_path: Path):
    source = tmp_path / "bad.csv"
    source.write_bytes(b"\xff\xfe\xfd")
    report = validate_csv(source, declared_temperature_unit="degC")
    assert report.status == "INVALID"
    assert report.issues[0].code == "UNREADABLE_FILE"


def test_duplicate_records_invalid_timestamp_and_reproducible_report(tmp_path: Path):
    source = tmp_path / "raw.csv"
    content = row("not-a-time,20,20,s,r") + "not-a-time,20,20,s,r\n"
    write_csv(source, content)
    first = validate_csv(source, declared_temperature_unit="degC").to_dict()
    second = validate_csv(source, declared_temperature_unit="degC").to_dict()
    assert first == second
    assert {issue["code"] for issue in first["issues"]} >= {"INVALID_TIMESTAMP", "DUPLICATE_RECORD"}

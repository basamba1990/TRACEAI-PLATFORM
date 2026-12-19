from pathlib import Path
from traceai.ingestion import validate_csv


def write_csv(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def test_missing_unit_is_inconclusive(tmp_path: Path):
    source = tmp_path / "raw.csv"
    write_csv(source, "timestamp_utc,reference_temperature_c,sensor_temperature_c,sensor_id,reference_instrument_id\n2026-01-01T00:00:00Z,20,20,s,r\n")
    report = validate_csv(source)
    assert report.status == "INCONCLUSIVE"
    assert report.metrology_status == "NOT_EVALUATED"


def test_valid_structure_does_not_make_metrological_claim(tmp_path: Path):
    source = tmp_path / "raw.csv"
    write_csv(source, "timestamp_utc,reference_temperature_c,sensor_temperature_c,sensor_id,reference_instrument_id\n2026-01-01T00:00:00Z,20,20,s,r\n")
    report = validate_csv(source, declared_temperature_unit="degC")
    assert report.status == "VALID_STRUCTURE"
    assert report.metrology_status == "NOT_EVALUATED"


def test_duplicate_and_invalid_values_are_reported(tmp_path: Path):
    source = tmp_path / "raw.csv"
    write_csv(source, "timestamp_utc,reference_temperature_c,sensor_temperature_c,sensor_id,reference_instrument_id\nnot-a-time,20,x,s,r\nnot-a-time,20,x,s,r\n")
    report = validate_csv(source, declared_temperature_unit="degC")
    codes = {issue.code for issue in report.issues}
    assert {"INVALID_TIMESTAMP", "INVALID_NUMERIC", "DUPLICATE_RECORD"} <= codes

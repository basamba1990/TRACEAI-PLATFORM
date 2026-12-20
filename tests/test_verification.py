import json
from pathlib import Path

from traceai.evidence import write_manifest
from traceai.evidence_verifier import verify_package
from traceai.independent_comparator import compare_results


def package(tmp_path: Path):
    source = tmp_path / "raw.csv"
    source.write_bytes(b"synthetic evidence\n")
    manifest = tmp_path / "manifest.json"
    write_manifest(source, manifest)
    return source, manifest


def test_original_package_is_verified(tmp_path):
    source, manifest = package(tmp_path)
    original = source.read_bytes()
    report = verify_package(manifest, source)
    assert report.status == "VERIFIED"
    assert report.metrology_status == "NOT_EVALUATED"
    assert source.read_bytes() == original


def test_modified_source_fails_hash_check(tmp_path):
    source, manifest = package(tmp_path)
    source.write_bytes(b"modified evidence\n")
    report = verify_package(manifest, source)
    assert report.status == "FAILED"
    assert any(issue.code == "SOURCE_HASH_MISMATCH" for issue in report.issues)


def test_tampered_manifest_fails(tmp_path):
    source, manifest = package(tmp_path)
    data = json.loads(manifest.read_text())
    data["source"]["sha256"] = "0" * 64
    manifest.write_text(json.dumps(data), encoding="utf-8")
    report = verify_package(manifest, source)
    assert report.status == "FAILED"


def test_missing_metadata_fails(tmp_path):
    source, manifest = package(tmp_path)
    data = json.loads(manifest.read_text())
    del data["source"]["size_bytes"]
    manifest.write_text(json.dumps(data), encoding="utf-8")
    report = verify_package(manifest, source)
    assert report.status == "FAILED"
    assert any(issue.code == "MISSING_SOURCE_FIELD" for issue in report.issues)


def test_missing_source_is_incomplete(tmp_path):
    _, manifest = package(tmp_path)
    source = tmp_path / "raw.csv"
    source.unlink()
    report = verify_package(manifest, source)
    assert report.status == "INCOMPLETE"


def test_version_mismatch_fails(tmp_path):
    source, manifest = package(tmp_path)
    report = verify_package(manifest, source, expected_version="9.9.9")
    assert report.status == "FAILED"
    assert any(issue.code == "SOFTWARE_VERSION_MISMATCH" for issue in report.issues)


def test_independent_comparator_detects_different_result():
    assert not compare_results({"value": 1}, {"value": 1})
    assert compare_results({"value": 1}, {"value": 2})[0].code == "RESULT_MISMATCH"

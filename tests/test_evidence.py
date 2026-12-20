import hashlib
import json
import os
from pathlib import Path
import pytest
from traceai.evidence import build_manifest, sha256_file, write_manifest


def test_sha256_known_bytes(tmp_path: Path):
    source = tmp_path / "raw.csv"
    raw = b"a,b\n1,2\n"
    source.write_bytes(raw)
    assert sha256_file(source) == hashlib.sha256(raw).hexdigest()


def test_manifest_preserves_source_and_marks_not_evaluated(tmp_path: Path):
    source = tmp_path / "raw.csv"
    raw = b"timestamp_utc,temperature_c\n2026-01-01T00:00:00Z,20.0\n"
    source.write_bytes(raw)
    manifest = build_manifest(source)
    assert manifest["source"]["sha256"] == hashlib.sha256(raw).hexdigest()
    assert manifest["source"]["size_bytes"] == len(raw)
    assert manifest["metrology"]["status"] == "NOT_EVALUATED"
    assert source.read_bytes() == raw


def test_manifest_json_round_trip(tmp_path: Path):
    source = tmp_path / "raw.csv"
    source.write_text("x\n1\n", encoding="utf-8")
    output = tmp_path / "out" / "manifest.json"
    result = write_manifest(source, output)
    assert json.loads(output.read_text(encoding="utf-8")) == result


def test_missing_source_is_explicit(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        build_manifest(tmp_path / "missing.csv")


@pytest.mark.parametrize("output_kind", ["same", "resolved", "symlink"])
def test_manifest_never_overwrites_source(tmp_path: Path, output_kind: str):
    source = tmp_path / "raw.csv"
    original = b"immutable source bytes\n"
    source.write_bytes(original)
    if output_kind == "same":
        output = source
    elif output_kind == "resolved":
        output = source.parent / "." / source.name
    else:
        output = tmp_path / "manifest.json"
        output.symlink_to(source)
    with pytest.raises(ValueError, match="conflicts"):
        write_manifest(source, output)
    assert source.read_bytes() == original
    assert output_kind != "symlink" or os.path.islink(output)

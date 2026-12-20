import zipfile
from pathlib import Path
from traceai.evidence_package import create_package, verify_package_archive
from traceai.independent_audit import CONFIRMED, DISCREPANCY_FOUND, audit_package_independently, compare_audits

def test_independent_audit_confirms_clean_package(tmp_path):
    source = tmp_path / "input"; source.mkdir(); (source / "evidence.csv").write_text("time,value\n2026-12-20T10:00:00Z,21.5\n")
    archive = tmp_path / "evidence.zip"; create_package(source, archive)
    report = audit_package_independently(archive)
    assert report["overall"] == CONFIRMED

def test_independent_audit_finds_payload_anomaly(tmp_path):
    source = tmp_path / "input"; source.mkdir(); (source / "evidence.csv").write_text("time,value\n2026-12-20T10:00:00Z,21.5\n")
    original = tmp_path / "original.zip"; changed = tmp_path / "changed.zip"; create_package(source, original)
    with zipfile.ZipFile(original) as src, zipfile.ZipFile(changed, "w") as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename == "source-data/evidence.csv": data = data.replace(b"21.5", b"99.9")
            dst.writestr(info, data)
    report = audit_package_independently(changed)
    assert report["overall"] == DISCREPANCY_FOUND
    assert any(f["status"] == DISCREPANCY_FOUND for f in report["findings"])

def test_comparison_preserves_divergence(tmp_path):
    left = {"findings": [{"check": "hash:x", "status": CONFIRMED}]}
    right = {"findings": [{"check": "hash:x", "status": DISCREPANCY_FOUND}]}
    result = compare_audits(left, right)
    assert result["status"] == DISCREPANCY_FOUND
    assert result["divergences"][0]["check"] == "hash:x"

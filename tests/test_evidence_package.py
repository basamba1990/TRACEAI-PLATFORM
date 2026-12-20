import json
import zipfile
from pathlib import Path
from traceai.evidence_package import create_package, verify_package_archive


def make_source(tmp_path):
    source = tmp_path / "source"
    (source / "nested").mkdir(parents=True)
    (source / "nested" / "data.csv").write_text("x,y\n1,2\n", encoding="utf-8")
    return source


def create(tmp_path):
    archive = tmp_path / "evidence.zip"
    create_package(make_source(tmp_path), archive, title="Synthetic test")
    return archive


def test_intact_package_verifies_offline(tmp_path):
    result = verify_package_archive(create(tmp_path))
    assert result["status"] == "VERIFIED"
    assert result["checks"] == {"structure": "VERIFIED", "hashes": "VERIFIED", "schema": "VERIFIED", "ro_crate": "VERIFIED"}
    assert "not authenticity" in result["claim_scope"]


def rewrite_zip(source, target, changes):
    with zipfile.ZipFile(source) as old, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as new:
        for info in old.infolist():
            if info.filename not in changes:
                new.writestr(info.filename, old.read(info.filename))
        for name, data in changes.items():
            if data is not None:
                new.writestr(name, data)


def test_modified_payload_detected(tmp_path):
    archive = create(tmp_path)
    changed = tmp_path / "changed.zip"
    rewrite_zip(archive, changed, {"source-data/nested/data.csv": b"x,y\n9,9\n"})
    assert verify_package_archive(changed)["status"] == "REJECTED"


def test_deleted_payload_detected(tmp_path):
    archive = create(tmp_path)
    changed = tmp_path / "deleted.zip"
    rewrite_zip(archive, changed, {"source-data/nested/data.csv": None})
    assert verify_package_archive(changed)["status"] == "INCOMPLETE"


def test_modified_manifest_detected_by_package_index(tmp_path):
    archive = create(tmp_path)
    changed = tmp_path / "manifest.zip"
    with zipfile.ZipFile(archive) as z:
        manifest = json.loads(z.read("manifest.json"))
    manifest["files"][0]["sha256"] = "0" * 64
    rewrite_zip(archive, changed, {"manifest.json": json.dumps(manifest).encode()})
    assert verify_package_archive(changed)["status"] == "REJECTED"


def test_unknown_schema_rejected(tmp_path):
    archive = create(tmp_path)
    changed = tmp_path / "unknown.zip"
    with zipfile.ZipFile(archive) as z:
        package = json.loads(z.read("package.json"))
    package["schema_version"] = "99.0.0"
    rewrite_zip(archive, changed, {"package.json": json.dumps(package).encode()})
    assert verify_package_archive(changed)["status"] == "REJECTED"


def test_missing_required_package_file_is_incomplete(tmp_path):
    archive = create(tmp_path)
    changed = tmp_path / "incomplete.zip"
    rewrite_zip(archive, changed, {"ro-crate-metadata.json": None})
    assert verify_package_archive(changed)["status"] == "INCOMPLETE"


def test_path_traversal_member_rejected(tmp_path):
    archive = create(tmp_path)
    changed = tmp_path / "traversal.zip"
    rewrite_zip(archive, changed, {"../escape.txt": b"no"})
    assert verify_package_archive(changed)["status"] == "REJECTED"


def test_source_symlink_rejected(tmp_path):
    source = make_source(tmp_path)
    outside = tmp_path / "outside.txt"
    outside.write_text("private", encoding="utf-8")
    (source / "leak.txt").symlink_to(outside)
    try:
        create_package(source, tmp_path / "linked.zip")
    except ValueError as exc:
        assert "symbolic links" in str(exc)
    else:
        raise AssertionError("symlink source should have been rejected")

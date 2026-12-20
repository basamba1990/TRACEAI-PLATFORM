"""Portable TRACEAI evidence-package prototype and offline verifier (stdlib only).

Integrity checks do not authenticate a producer or establish truth, completeness,
scientific validity, or the fact that claimed actions occurred.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

from .version import __version__

FORMAT_ID = "TRACEAI_EVIDENCE_PACKAGE"
SCHEMA_VERSION = "0.1.0"
PACKAGE_FILE = "package.json"
MANIFEST_FILE = "manifest.json"
RO_CRATE_FILE = "ro-crate-metadata.json"
README_FILE = "README.md"
REQUIRED_ROOT_FILES = {PACKAGE_FILE, MANIFEST_FILE, RO_CRATE_FILE, README_FILE}
MAX_MEMBERS = 10_000
MAX_TOTAL_BYTES = 200 * 1024 * 1024
MAX_FILE_BYTES = 100 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_bytes(data: Any) -> bytes:
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def _read_json(raw: bytes) -> Any:
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f"invalid JSON constant: {x}")))


def _safe_archive_name(name: str) -> bool:
    if not name or "\\" in name or name.startswith("/") or "\x00" in name:
        return False
    p = PurePosixPath(name)
    return str(p) == name and not p.is_absolute() and all(part not in ("", ".", "..") for part in p.parts)


def create_package(source_dir: str | Path, output_zip: str | Path, *, title: str = "TRACEAI evidence package") -> dict[str, Any]:
    source = Path(source_dir).resolve(strict=True)
    output = Path(output_zip).resolve(strict=False)
    if not source.is_dir():
        raise ValueError("source must be a directory")
    if output == source or source in output.parents:
        raise ValueError("output archive must be outside the source directory")
    files: dict[str, bytes] = {}
    total_source_bytes = 0
    for path in sorted(source.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"symbolic links are not accepted: {path.relative_to(source)}")
        if path.is_file():
            rel = path.relative_to(source).as_posix()
            if not _safe_archive_name(rel):
                raise ValueError(f"unsafe source path: {rel}")
            if rel in REQUIRED_ROOT_FILES:
                raise ValueError(f"source path conflicts with reserved package file: {rel}")
            if path.stat().st_size > MAX_FILE_BYTES:
                raise ValueError(f"file exceeds size limit: {rel}")
            total_source_bytes += path.stat().st_size
            if total_source_bytes > MAX_TOTAL_BYTES:
                raise ValueError("source data exceeds total package size limit")
            files[f"source-data/{rel}"] = path.read_bytes()
    if not files:
        raise ValueError("source directory contains no evidence files")
    if len(files) + len(REQUIRED_ROOT_FILES) > MAX_MEMBERS:
        raise ValueError("package exceeds member-count limit")

    crate_graph = [
        {"@id": "ro-crate-metadata.json", "@type": "CreativeWork",
         "conformsTo": {"@id": "https://w3id.org/ro/crate/1.1"}, "about": {"@id": "./"}},
        {"@id": "./", "@type": "Dataset", "name": title,
         "hasPart": [{"@id": name} for name in sorted(files)]},
    ]
    crate = {"@context": "https://w3id.org/ro/crate/1.1/context", "@graph": crate_graph}
    readme = ("# TRACEAI evidence package\n\n"
              "Format prototype: TRACEAI_EVIDENCE_PACKAGE 0.1.0; RO-Crate 1.1 metadata profile.\n\n"
              "Verify offline with `traceai-package verify <archive.zip>`. Integrity does not prove authenticity, truth, completeness, or scientific validity.\n")
    files[RO_CRATE_FILE] = _json_bytes(crate)
    files[README_FILE] = readme.encode("utf-8")
    manifest = {
        "manifest_schema": "traceai.package-manifest/0.1.0",
        "hash_algorithm": "sha256",
        "files": [{"path": name, "size_bytes": len(data), "sha256": sha256_bytes(data)}
                  for name, data in sorted(files.items())],
    }
    manifest_raw = _json_bytes(manifest)
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    package = {
        "format": FORMAT_ID,
        "schema_version": SCHEMA_VERSION,
        "package_id": str(uuid.uuid4()),
        "created_at": created,
        "producer": {"name": "TRACEAI", "software_version": __version__},
        "manifest": {"path": MANIFEST_FILE, "sha256": sha256_bytes(manifest_raw)},
        "claims": {"authenticity": "NOT_EVALUATED", "scientific_validity": "NOT_EVALUATED"},
    }
    package_raw = _json_bytes(package)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            archive.writestr(name, data)
        archive.writestr(MANIFEST_FILE, manifest_raw)
        archive.writestr(PACKAGE_FILE, package_raw)
    return {"status": "RECORDED", "package_id": package["package_id"], "archive": str(output),
            "files": len(files), "claims": package["claims"]}


def verify_package_archive(archive_path: str | Path) -> dict[str, Any]:
    issues: list[str] = []
    checks = {"structure": "NOT_EVALUATED", "hashes": "NOT_EVALUATED", "schema": "NOT_EVALUATED", "ro_crate": "NOT_EVALUATED"}
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            infos = archive.infolist()
            if len(infos) > MAX_MEMBERS:
                return {"status": "REJECTED", "issues": ["archive member-count limit exceeded"], "checks": checks}
            names = [i.filename for i in infos]
            if len(set(names)) != len(names):
                issues.append("duplicate archive member names")
            if any(not _safe_archive_name(n) for n in names):
                issues.append("unsafe archive member path")
            if any(stat.S_ISLNK((i.external_attr >> 16) & 0xFFFF) for i in infos):
                issues.append("symbolic link archive members are not accepted")
            if any(i.is_dir() for i in infos):
                issues.append("directory entries are not accepted; include files only")
            if any(i.file_size > MAX_FILE_BYTES for i in infos) or sum(i.file_size for i in infos) > MAX_TOTAL_BYTES:
                issues.append("archive size limit exceeded")
            if issues:
                return {"status": "REJECTED", "issues": issues, "checks": checks}
            if not REQUIRED_ROOT_FILES.issubset(names):
                checks["structure"] = "INCOMPLETE"
                return {"status": "INCOMPLETE", "issues": ["required package root files missing"], "checks": checks}
            sizes: dict[str, int] = {}
            digests: dict[str, str] = {}
            root_data: dict[str, bytes] = {}
            total_actual = 0
            root_names = REQUIRED_ROOT_FILES
            for info in infos:
                digest = hashlib.sha256()
                chunks = bytearray() if info.filename in root_names else None
                size = 0
                with archive.open(info, "r") as stream:
                    while chunk := stream.read(1024 * 1024):
                        size += len(chunk)
                        total_actual += len(chunk)
                        if size > MAX_FILE_BYTES or total_actual > MAX_TOTAL_BYTES:
                            raise ValueError("decompressed archive exceeds size limits")
                        digest.update(chunk)
                        if chunks is not None:
                            if size > 10 * 1024 * 1024:
                                raise ValueError("package metadata file exceeds 10 MiB")
                            chunks.extend(chunk)
                sizes[info.filename] = size
                digests[info.filename] = digest.hexdigest()
                if chunks is not None:
                    root_data[info.filename] = bytes(chunks)

            package = _read_json(root_data[PACKAGE_FILE])
            if not isinstance(package, dict):
                raise ValueError("package.json must be an object")
            if package.get("format") != FORMAT_ID or package.get("schema_version") != SCHEMA_VERSION:
                checks["schema"] = "REJECTED"
                return {"status": "REJECTED", "issues": ["unknown or unsupported package format/schema version"], "checks": checks}
            checks["schema"] = "VERIFIED"
            package_id = package.get("package_id")
            timestamp = package.get("created_at")
            producer = package.get("producer")
            manifest_ref = package.get("manifest")
            if not isinstance(package_id, str) or not package_id or not isinstance(producer, dict) or not all(isinstance(producer.get(k), str) and producer.get(k) for k in ("name", "software_version")):
                raise ValueError("package identity or producer metadata is invalid")
            if not isinstance(timestamp, str):
                raise ValueError("created_at timestamp is required")
            try:
                parsed_time = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError as exc:
                raise ValueError("created_at must be ISO-8601") from exc
            if parsed_time.tzinfo is None or parsed_time.utcoffset() is None:
                raise ValueError("created_at must include an explicit timezone")
            if not isinstance(manifest_ref, dict) or manifest_ref.get("path") != MANIFEST_FILE:
                raise ValueError("unsupported manifest path")
            manifest_raw = root_data[MANIFEST_FILE]
            manifest_digest = manifest_ref.get("sha256")
            if not isinstance(manifest_digest, str) or sha256_bytes(manifest_raw) != manifest_digest:
                checks["hashes"] = "REJECTED"
                return {"status": "REJECTED", "issues": ["manifest digest mismatch"], "checks": checks}
            manifest = _read_json(manifest_raw)
            if not isinstance(manifest, dict) or manifest.get("manifest_schema") != "traceai.package-manifest/0.1.0" or manifest.get("hash_algorithm") != "sha256":
                raise ValueError("invalid or unsupported integrity manifest schema")
            entries = manifest.get("files")
            if not isinstance(entries, list) or not entries:
                raise ValueError("manifest files must be a non-empty list")
            expected: dict[str, dict[str, Any]] = {}
            for entry in entries:
                if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) or not _safe_archive_name(entry["path"]):
                    raise ValueError("invalid manifest file entry/path")
                if entry["path"] in expected or entry["path"] in (PACKAGE_FILE, MANIFEST_FILE):
                    raise ValueError("duplicate or reserved path in manifest")
                if entry["path"] not in (RO_CRATE_FILE, README_FILE) and not entry["path"].startswith("source-data/"):
                    raise ValueError("unsupported package content path")
                expected[entry["path"]] = entry
            actual = set(names) - {PACKAGE_FILE, MANIFEST_FILE}
            if set(expected) != actual:
                missing = sorted(set(expected) - actual)
                extra = sorted(actual - set(expected))
                checks["structure"] = "INCOMPLETE" if missing else "REJECTED"
                issues.append(f"archive/manifest file set mismatch; missing={missing}, unlisted={extra}")
            else:
                checks["structure"] = "VERIFIED"
            hash_issues = []
            for name, entry in expected.items():
                if name not in actual:
                    continue
                recorded_size, recorded_hash = entry.get("size_bytes"), entry.get("sha256")
                if (isinstance(recorded_size, bool) or not isinstance(recorded_size, int) or
                        not isinstance(recorded_hash, str) or len(recorded_hash) != 64 or
                        any(char not in "0123456789abcdef" for char in recorded_hash)):
                    raise ValueError(f"invalid size or SHA-256 metadata for {name}")
                if recorded_size != sizes[name] or recorded_hash != digests[name]:
                    hash_issues.append(name)
            if hash_issues:
                checks["hashes"] = "REJECTED"
                issues.append(f"payload digest/size mismatch: {sorted(hash_issues)}")
            elif checks["structure"] == "VERIFIED":
                checks["hashes"] = "VERIFIED"
            crate = _read_json(root_data[RO_CRATE_FILE])
            graph = crate.get("@graph") if isinstance(crate, dict) else None
            if not isinstance(crate, dict) or crate.get("@context") != "https://w3id.org/ro/crate/1.1/context" or not isinstance(graph, list):
                checks["ro_crate"] = "REJECTED"
                issues.append("RO-Crate 1.1 context/graph missing or invalid")
            else:
                dataset = next((item for item in graph if isinstance(item, dict) and item.get("@id") == "./"), None)
                descriptor = next((item for item in graph if isinstance(item, dict) and item.get("@id") == RO_CRATE_FILE), None)
                linked = dataset.get("hasPart") if isinstance(dataset, dict) else None
                linked_ids = {item.get("@id") for item in linked if isinstance(item, dict)} if isinstance(linked, list) else set()
                expected_linked = {name for name in expected if name.startswith("source-data/")}
                dataset_types = dataset.get("@type") if isinstance(dataset, dict) else None
                if not (dataset_types == "Dataset" or isinstance(dataset_types, list) and "Dataset" in dataset_types):
                    checks["ro_crate"] = "REJECTED"
                    issues.append("RO-Crate root Dataset entity invalid")
                elif not isinstance(descriptor, dict) or descriptor.get("@type") != "CreativeWork" or descriptor.get("about") != {"@id": "./"} or descriptor.get("conformsTo") != {"@id": "https://w3id.org/ro/crate/1.1"}:
                    checks["ro_crate"] = "REJECTED"
                    issues.append("RO-Crate metadata descriptor invalid")
                elif not isinstance(linked, list) or len(linked_ids) != len(linked) or not expected_linked or linked_ids != expected_linked:
                    checks["ro_crate"] = "REJECTED"
                    issues.append("RO-Crate hasPart relations do not match source-data files")
                else:
                    checks["ro_crate"] = "VERIFIED"
            if issues:
                status = "REJECTED" if "REJECTED" in checks.values() else "INCOMPLETE"
            else:
                status = "VERIFIED"
            return {"status": status, "package_id": package.get("package_id"), "issues": issues,
                    "checks": checks, "file_count": len(expected),
                    "claim_scope": "offline structure and digest consistency only; not authenticity, truth, completeness, or scientific validity"}
    except FileNotFoundError:
        return {"status": "INCOMPLETE", "issues": ["archive does not exist"], "checks": checks}
    except (zipfile.BadZipFile, KeyError, UnicodeDecodeError, json.JSONDecodeError, ValueError, OSError, RuntimeError, EOFError, TypeError) as exc:
        return {"status": "REJECTED", "issues": [str(exc)], "checks": checks}

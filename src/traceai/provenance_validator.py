"""Independent source-file provenance checks."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from .verification_report import VerificationIssue


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_provenance(manifest: dict[str, Any], source_path: Path) -> list[VerificationIssue]:
    if not source_path.is_file():
        return [VerificationIssue("SOURCE_MISSING", f"Source file does not exist: {source_path}", "INCOMPLETE")]
    expected = manifest.get("source", {})
    issues: list[VerificationIssue] = []
    if expected.get("file_name") != source_path.name:
        issues.append(VerificationIssue("SOURCE_NAME_MISMATCH", "Manifest file_name does not match the supplied source"))
    actual_size = source_path.stat().st_size
    if expected.get("size_bytes") != actual_size:
        issues.append(VerificationIssue("SOURCE_SIZE_MISMATCH", "Manifest size_bytes does not match the source"))
    if expected.get("sha256") != _sha256(source_path):
        issues.append(VerificationIssue("SOURCE_HASH_MISMATCH", "Manifest sha256 does not match the source"))
    return issues

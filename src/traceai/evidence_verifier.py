"""Independent verification orchestration for technical evidence packages."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .manifest_validator import validate_manifest
from .provenance_validator import validate_provenance
from .version import __version__
from .version_validator import validate_version
from .verification_report import VerificationIssue, VerificationReport


def _status(issues: list[VerificationIssue]) -> str:
    if not issues:
        return "VERIFIED"
    if any(issue.severity == "INCOMPLETE" for issue in issues):
        return "INCOMPLETE"
    return "FAILED"


def verify_package(manifest_path: str | Path, source_path: str | Path | None = None, *, expected_version: str | None = __version__) -> VerificationReport:
    manifest_file = Path(manifest_path)
    checks = ["manifest_structure", "source_provenance", "software_version"]
    if not manifest_file.is_file():
        return VerificationReport("INCOMPLETE", str(manifest_file), None, tuple(checks), (VerificationIssue("MANIFEST_MISSING", "Manifest file does not exist", "INCOMPLETE"),))
    try:
        manifest: Any = json.loads(manifest_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return VerificationReport("FAILED", str(manifest_file), None, tuple(checks), (VerificationIssue("MANIFEST_UNREADABLE", str(exc)),))
    issues = validate_manifest(manifest)
    if not isinstance(manifest, dict):
        return VerificationReport(_status(issues), str(manifest_file), None, tuple(checks), tuple(issues))
    source_meta = manifest.get("source") if isinstance(manifest.get("source"), dict) else {}
    source = Path(source_path) if source_path is not None else manifest_file.parent / str(source_meta.get("file_name", ""))
    issues.extend(validate_provenance(manifest, source))
    issues.extend(validate_version(manifest, expected_version))
    return VerificationReport(_status(issues), str(manifest_file), str(source), tuple(checks), tuple(issues), manifest.get("metrology", {}).get("status", "UNKNOWN"))

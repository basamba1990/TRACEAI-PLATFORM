"""Independent structural validation of a TRACEAI evidence manifest."""
from __future__ import annotations

from typing import Any

from .verification_report import VerificationIssue


def validate_manifest(manifest: Any) -> list[VerificationIssue]:
    issues: list[VerificationIssue] = []
    if not isinstance(manifest, dict):
        return [VerificationIssue("MANIFEST_NOT_OBJECT", "Manifest root must be a JSON object")]
    if manifest.get("manifest_schema") != "traceai.evidence-manifest/0.1.0":
        issues.append(VerificationIssue("INVALID_MANIFEST_SCHEMA", "Unsupported or missing manifest_schema"))
    if not isinstance(manifest.get("software_version"), str) or not manifest["software_version"]:
        issues.append(VerificationIssue("MISSING_SOFTWARE_VERSION", "software_version is required"))
    source = manifest.get("source")
    if not isinstance(source, dict):
        issues.append(VerificationIssue("MISSING_SOURCE_METADATA", "source metadata object is required"))
    else:
        for field in ("file_name", "size_bytes", "sha256"):
            if field not in source:
                issues.append(VerificationIssue("MISSING_SOURCE_FIELD", f"source.{field} is required"))
        if "size_bytes" in source and (not isinstance(source["size_bytes"], int) or source["size_bytes"] < 0):
            issues.append(VerificationIssue("INVALID_SOURCE_SIZE", "source.size_bytes must be a non-negative integer"))
        if "sha256" in source and (not isinstance(source["sha256"], str) or len(source["sha256"]) != 64):
            issues.append(VerificationIssue("INVALID_SOURCE_HASH", "source.sha256 must be a SHA-256 hex digest"))
    metrology = manifest.get("metrology")
    if not isinstance(metrology, dict) or metrology.get("status") != "NOT_EVALUATED":
        issues.append(VerificationIssue("METROLOGY_STATUS_NOT_SAFE", "Technical verification requires metrology.status=NOT_EVALUATED"))
    return issues

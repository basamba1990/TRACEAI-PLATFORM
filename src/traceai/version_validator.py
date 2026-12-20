"""Version consistency checks kept separate from manifest production."""
from __future__ import annotations

from typing import Any

from .verification_report import VerificationIssue


def validate_version(manifest: dict[str, Any], expected_version: str | None) -> list[VerificationIssue]:
    if expected_version is None:
        return [VerificationIssue("VERSION_NOT_EVALUATED", "No expected software version was supplied", "INCOMPLETE")]
    if manifest.get("software_version") != expected_version:
        return [VerificationIssue("SOFTWARE_VERSION_MISMATCH", "Manifest software_version differs from expected version")]
    return []

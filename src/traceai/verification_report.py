"""Structured technical verification reports; no metrological conclusion."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class VerificationIssue:
    code: str
    message: str
    severity: str = "ERROR"


@dataclass(frozen=True)
class VerificationReport:
    status: str
    manifest: str
    source: str | None
    checks: tuple[str, ...]
    issues: tuple[VerificationIssue, ...]
    metrology_status: str = "NOT_EVALUATED"

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "manifest": self.manifest,
            "source": self.source,
            "checks": list(self.checks),
            "issues": [asdict(issue) for issue in self.issues],
            "metrology_status": self.metrology_status,
        }

"""Independent, deliberately separate audit pass for TRACEAI evidence packages.

This module does not call the producer's verifier for its essential checks. It
recomputes archive member hashes and validates a small evidence contract locally.
It is an experimental audit aid, not a certification or metrological assessment.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

CONFIRMED = "CONFIRMED"
DISCREPANCY_FOUND = "DISCREPANCY_FOUND"
INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
NOT_REPRODUCIBLE = "NOT_REPRODUCIBLE"
NOT_EVALUATED = "NOT_EVALUATED"

@dataclass(frozen=True)
class AuditFinding:
    check: str
    status: str
    observed: Any = None
    expected: Any = None
    note: str = ""
    def as_dict(self) -> dict[str, Any]:
        return {k: v for k, v in {"check": self.check, "status": self.status, "observed": self.observed, "expected": self.expected, "note": self.note}.items() if v is not None and v != ""}

def _json(raw: bytes) -> Any:
    return json.loads(raw.decode("utf-8"))

def audit_package_independently(archive_path: str | Path) -> dict[str, Any]:
    """Audit package structure and hashes without calling traceai.evidence_package."""
    findings: list[AuditFinding] = []
    try:
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            required = {"package.json", "manifest.json", "ro-crate-metadata.json", "README.md"}
            findings.append(AuditFinding("required_members", CONFIRMED if required.issubset(names) else DISCREPANCY_FOUND, sorted(set(names) & required), sorted(required)))
            if len(names) != len(set(names)):
                findings.append(AuditFinding("duplicate_members", DISCREPANCY_FOUND, note="Duplicate ZIP member names found"))
            else:
                findings.append(AuditFinding("duplicate_members", CONFIRMED))
            package = _json(archive.read("package.json"))
            manifest = _json(archive.read("manifest.json"))
            manifest_digest = hashlib.sha256(archive.read("manifest.json")).hexdigest()
            claimed = package.get("manifest", {}).get("sha256")
            findings.append(AuditFinding("manifest_digest", CONFIRMED if claimed == manifest_digest else DISCREPANCY_FOUND, manifest_digest, claimed))
            entries = {entry["path"]: entry for entry in manifest.get("files", []) if isinstance(entry, dict) and isinstance(entry.get("path"), str)}
            for name, entry in sorted(entries.items()):
                if name not in names:
                    findings.append(AuditFinding(f"member:{name}", INSUFFICIENT_EVIDENCE, note="Manifest entry is absent from archive")); continue
                data = archive.read(name)
                digest = hashlib.sha256(data).hexdigest()
                status = CONFIRMED if digest == entry.get("sha256") and len(data) == entry.get("size_bytes") else DISCREPANCY_FOUND
                findings.append(AuditFinding(f"hash:{name}", status, {"sha256": digest, "size_bytes": len(data)}, {"sha256": entry.get("sha256"), "size_bytes": entry.get("size_bytes")}))
            if "ro-crate-metadata.json" in names:
                crate = _json(archive.read("ro-crate-metadata.json"))
                graph = crate.get("@graph", []) if isinstance(crate, dict) else []
                findings.append(AuditFinding("ro_crate_graph", CONFIRMED if isinstance(graph, list) and any(x.get("@id") == "./" for x in graph if isinstance(x, dict)) else DISCREPANCY_FOUND))
    except (OSError, KeyError, ValueError, json.JSONDecodeError, zipfile.BadZipFile) as exc:
        findings.append(AuditFinding("audit_execution", INSUFFICIENT_EVIDENCE, note=str(exc)))
    overall = CONFIRMED if findings and all(f.status == CONFIRMED for f in findings) else DISCREPANCY_FOUND if any(f.status == DISCREPANCY_FOUND for f in findings) else INSUFFICIENT_EVIDENCE
    return {"report_schema": "traceai.independent-audit-report/0.1.0", "auditor": "TRACEAI experimental independent implementation", "overall": overall, "findings": [f.as_dict() for f in findings], "limitations": ["Independent implementation is local software, not an accredited auditor.", "This audit checks package evidence and reproducibility, not scientific truth or metrological conformity.", "Identity, completeness of source data, and organizational independence remain outside this prototype."]}

def compare_audits(traceai_report: dict[str, Any], independent_report: dict[str, Any]) -> dict[str, Any]:
    """Compare only explicit check statuses; preserve every divergence."""
    left = {x.get("check"): x.get("status") for x in traceai_report.get("findings", [])}
    right = {x.get("check"): x.get("status") for x in independent_report.get("findings", [])}
    divergences = []
    for check in sorted(set(left) | set(right)):
        if left.get(check) != right.get(check):
            divergences.append({"check": check, "traceai_status": left.get(check, NOT_EVALUATED), "independent_status": right.get(check, NOT_EVALUATED)})
    return {"comparison_schema": "traceai.audit-comparison/0.1.0", "status": CONFIRMED if not divergences else DISCREPANCY_FOUND, "divergences": divergences, "limitations": ["Agreement is not proof of correctness when implementations share assumptions."]}

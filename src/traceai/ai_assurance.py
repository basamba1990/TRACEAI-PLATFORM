"""Minimal AI evidence contract and technical inspection utilities.

This module records and checks evidence. It does not train a model or assess AI
quality, safety, validity, or reliability.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

AXES = (
    "integrity",
    "provenance",
    "reproducibility",
    "evaluation_quality",
    "limitations_risks",
)
TECHNICAL_STATUSES = frozenset({"VERIFIED", "FAILED", "INCOMPLETE", "NOT_EVALUATED"})


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class DatasetSplit:
    split: str
    dataset_id: str
    synthetic: bool
    origin: str
    transformation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_synthetic_case() -> dict[str, Any]:
    """Return metadata only; no training data or evaluation result is fabricated."""
    splits = (
        DatasetSplit("train", "traceai.synthetic.train/0.1.0", True, "generated fixture", "none declared"),
        DatasetSplit("validation", "traceai.synthetic.validation/0.1.0", True, "generated fixture", "none declared"),
        DatasetSplit("test", "traceai.synthetic.test/0.1.0", True, "generated fixture", "none declared"),
    )
    return {
        "case_id": "traceai.ai.synthetic-assurance/0.1.0",
        "data": {"synthetic": True, "splits": [item.to_dict() for item in splits]},
        "model": {"model_id": "not-trained", "version": "not-applicable", "artifact": None},
        "training": {"status": "NOT_EVALUATED", "configuration": {}, "environment": {}},
        "evaluation": {"protocol": None, "metrics": [], "results": None},
        "limitations": ["synthetic fixture only", "no quality or reliability conclusion"],
        "axes": {axis: "NOT_EVALUATED" for axis in AXES},
    }


def build_model_artifact_evidence(path: str | Path, *, model_id: str, version: str) -> dict[str, Any]:
    artifact = Path(path)
    if not artifact.is_file():
        raise FileNotFoundError(f"Model artifact does not exist: {artifact}")
    return {
        "model_id": model_id,
        "version": version,
        "artifact": {
            "file_name": artifact.name,
            "size_bytes": artifact.stat().st_size,
            "sha256": sha256_file(artifact),
        },
    }


def inspect_evidence(package: dict[str, Any], artifact_path: str | Path | None = None) -> dict[str, Any]:
    """Inspect evidence structure and artifact integrity; never infer model quality."""
    issues: list[str] = []
    data = package.get("data") if isinstance(package, dict) else None
    model = package.get("model") if isinstance(package, dict) else None
    if not isinstance(data, dict) or not isinstance(model, dict):
        return {"status": "INCOMPLETE", "issues": ["data and model sections are required"], "axes": {axis: "INCOMPLETE" for axis in AXES}}
    splits = data.get("splits")
    names = [item.get("split") for item in splits] if isinstance(splits, list) and all(isinstance(item, dict) for item in splits) else []
    if names != ["train", "validation", "test"] or len(set(names)) != 3:
        issues.append("dataset splits must contain distinct train, validation and test entries")
    if data.get("synthetic") is not True:
        issues.append("case data must explicitly declare synthetic=true")
    artifact = model.get("artifact")
    if artifact_path is not None and isinstance(artifact, dict):
        path = Path(artifact_path)
        if not path.is_file():
            issues.append("model artifact is missing")
        elif artifact.get("sha256") != sha256_file(path) or artifact.get("size_bytes") != path.stat().st_size:
            issues.append("model artifact integrity does not match recorded evidence")
    elif artifact is not None:
        issues.append("artifact evidence requires a supplied artifact path for inspection")
    axes = {axis: "NOT_EVALUATED" for axis in AXES}
    axes["integrity"] = "VERIFIED" if not issues and artifact_path is not None else ("FAILED" if issues else "INCOMPLETE")
    status = "VERIFIED" if not issues else "FAILED"
    return {"status": status, "issues": issues, "axes": axes, "model_id": model.get("model_id")}


def write_evidence(path: str | Path, package: dict[str, Any]) -> None:
    Path(path).write_text(json.dumps(package, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")

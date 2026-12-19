"""Non-metrological evidence primitives for TRACEAI V1."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    """Hash a file in binary read-only mode without changing its bytes."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(source_path: str | Path) -> dict[str, Any]:
    """Record source-file facts; make no claim about measurement validity."""
    path = Path(source_path)
    if not path.is_file():
        raise FileNotFoundError(f"Source file does not exist: {path}")
    return {
        "manifest_schema": "traceai.evidence-manifest/0.1.0",
        "source": {
            "file_name": path.name,
            "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        },
        "metrology": {
            "status": "NOT_EVALUATED",
            "reason": "No approved measurement model, uncertainty model, or decision rule is configured.",
        },
        "claims": {
            "integrity_scope": "Digest identifies these file bytes relative to this manifest.",
            "does_not_establish": [
                "submitter identity", "measurement accuracy", "calibration validity",
                "metrological traceability", "conformity"
            ],
        },
    }


def write_manifest(source_path: str | Path, output_path: str | Path) -> dict[str, Any]:
    manifest = build_manifest(source_path)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest

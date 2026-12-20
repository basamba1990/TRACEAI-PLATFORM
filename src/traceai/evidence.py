"""Non-metrological evidence primitives for TRACEAI V1."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

from .version import __version__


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
        "software_version": __version__,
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


def _paths_conflict(source_path: Path, output_path: Path) -> bool:
    """Return true when output could overwrite source, including symlink aliases."""
    source_resolved = source_path.resolve(strict=True)
    output_resolved = output_path.resolve(strict=False)
    if source_resolved == output_resolved:
        return True
    if output_path.exists():
        try:
            return os.path.samefile(source_path, output_path)
        except OSError:
            return False
    return False


def write_manifest(source_path: str | Path, output_path: str | Path) -> dict[str, Any]:
    """Write a manifest only when it cannot overwrite or alias the source file."""
    source = Path(source_path)
    output = Path(output_path)
    if not source.is_file():
        raise FileNotFoundError(f"Source file does not exist: {source}")
    if _paths_conflict(source, output):
        raise ValueError("Refusing to write manifest: output path conflicts with source file")
    manifest = build_manifest(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest

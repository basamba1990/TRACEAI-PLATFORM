import json
from pathlib import Path

from traceai.ai_assurance import build_model_artifact_evidence, build_synthetic_case, inspect_evidence


def test_synthetic_case_separates_three_data_splits_and_declares_synthetic():
    case = build_synthetic_case()
    assert case["data"]["synthetic"] is True
    assert [item["split"] for item in case["data"]["splits"]] == ["train", "validation", "test"]
    assert case["evaluation"]["results"] is None


def test_artifact_integrity_is_checked_without_model_quality_claim(tmp_path: Path):
    artifact = tmp_path / "model.json"
    artifact.write_text(json.dumps({"kind": "synthetic-placeholder"}), encoding="utf-8")
    evidence = build_synthetic_case()
    evidence["model"] = build_model_artifact_evidence(artifact, model_id="synthetic-model", version="0.1.0")
    report = inspect_evidence(evidence, artifact)
    assert report["status"] == "VERIFIED"
    assert report["axes"]["integrity"] == "VERIFIED"
    assert report["axes"]["evaluation_quality"] == "NOT_EVALUATED"


def test_modified_artifact_fails_integrity(tmp_path: Path):
    artifact = tmp_path / "model.bin"
    artifact.write_bytes(b"original")
    evidence = build_synthetic_case()
    evidence["model"] = build_model_artifact_evidence(artifact, model_id="synthetic-model", version="0.1.0")
    artifact.write_bytes(b"modified")
    report = inspect_evidence(evidence, artifact)
    assert report["status"] == "FAILED"
    assert report["axes"]["integrity"] == "FAILED"


def test_duplicate_split_is_incomplete_or_failed():
    evidence = build_synthetic_case()
    evidence["data"]["splits"][2]["split"] = "validation"
    report = inspect_evidence(evidence)
    assert report["status"] == "FAILED"
    assert report["axes"]["evaluation_quality"] == "NOT_EVALUATED"

"""Canonical comparison for recorded and independently reproduced technical results."""
from __future__ import annotations

import json
from typing import Any

from .verification_report import VerificationIssue


def compare_results(recorded: Any, reproduced: Any) -> list[VerificationIssue]:
    if recorded is None or reproduced is None:
        return [VerificationIssue("RESULT_MISSING", "Both recorded and reproduced results are required", "INCOMPLETE")]
    left = json.dumps(recorded, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    right = json.dumps(reproduced, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if left != right:
        return [VerificationIssue("RESULT_MISMATCH", "Recorded and reproduced results differ")]
    return []

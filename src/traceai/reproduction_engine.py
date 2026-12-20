"""Boundary for future reproduction checks; no measurement calculation is performed."""
from __future__ import annotations

from typing import Any

from .independent_comparator import compare_results


def compare_documented_results(recorded: Any, reproduced: Any):
    """Compare already-materialized technical results without recomputing metrology."""
    return compare_results(recorded, reproduced)

"""Small analytical benchmark descriptor for scientific-model provenance.

This is a mathematical development benchmark, not physical validation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ThermalBenchmark1D:
    domain_length_m: float = 1.0
    boundary_temperature_k: float = 300.0
    conductivity_w_mk: float = 2.0
    source_w_m3: float = 100.0
    benchmark_id: str = "traceai.thermal-1d.analytic/0.1.0"

    def __post_init__(self) -> None:
        if self.domain_length_m <= 0:
            raise ValueError("domain_length_m must be positive")
        if self.conductivity_w_mk <= 0:
            raise ValueError("conductivity_w_mk must be positive")

    def temperature(self, x_m: float) -> float:
        """Return the declared analytical reference T(x) for 0 <= x <= L."""
        if not 0.0 <= x_m <= self.domain_length_m:
            raise ValueError("x_m must lie inside the benchmark domain")
        x = x_m / self.domain_length_m
        amplitude = self.source_w_m3 * self.domain_length_m**2 / (2 * self.conductivity_w_mk)
        return self.boundary_temperature_k + amplitude * x * (1.0 - x)

    def specification(self) -> dict[str, Any]:
        """Serialize all benchmark parameters and verification dimensions."""
        return {
            "benchmark_id": self.benchmark_id,
            "model": {
                "equation": "-k d²T/dx² = q",
                "domain": {"x_min_m": 0.0, "x_max_m": self.domain_length_m},
                "boundary_conditions": {
                    "T_at_x_min_k": self.boundary_temperature_k,
                    "T_at_x_max_k": self.boundary_temperature_k,
                },
                "parameters": {
                    "k_w_mk": self.conductivity_w_mk,
                    "q_w_m3": self.source_w_m3,
                },
                "reference_solution": "T(x) = T_boundary + q L²/(2 k) (x/L)(1-x/L)",
            },
            "verification_dimensions": {
                "integrity_verification": "NOT_EVALUATED",
                "computational_verification": "NOT_EVALUATED",
                "numerical_verification": "NOT_EVALUATED",
                "physical_validation": "NOT_EVALUATED",
                "reproducibility": "NOT_EVALUATED",
            },
            "claims": [
                "mathematical development benchmark only",
                "does not validate an industrial physical model",
                "contains no experimental observations",
            ],
        }

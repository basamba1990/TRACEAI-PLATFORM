import pytest

from traceai.scientific_benchmark import ThermalBenchmark1D


def test_declared_analytical_solution_matches_boundary_and_midpoint():
    benchmark = ThermalBenchmark1D()
    assert benchmark.temperature(0.0) == pytest.approx(300.0)
    assert benchmark.temperature(1.0) == pytest.approx(300.0)
    assert benchmark.temperature(0.5) == pytest.approx(306.25)


def test_specification_records_parameters_and_separate_dimensions():
    spec = ThermalBenchmark1D().specification()
    assert spec["model"]["parameters"] == {"k_w_mk": 2.0, "q_w_m3": 100.0}
    assert set(spec["verification_dimensions"]) == {
        "integrity_verification",
        "computational_verification",
        "numerical_verification",
        "physical_validation",
        "reproducibility",
    }
    assert all(value == "NOT_EVALUATED" for value in spec["verification_dimensions"].values())


def test_benchmark_rejects_invalid_domain_and_outside_coordinate():
    with pytest.raises(ValueError):
        ThermalBenchmark1D(domain_length_m=0)
    with pytest.raises(ValueError):
        ThermalBenchmark1D().temperature(1.1)

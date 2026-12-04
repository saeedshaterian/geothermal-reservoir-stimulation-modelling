
import numpy as np
import pytest

from conftest import load_module


# ==========================================================
# ECONOMIC EDGE CASES
# ==========================================================

@pytest.mark.parametrize(
    "initial_cost, cashflows, expected",
    [
        (0.0, [100.0], 0.0),
        (100.0, [100.0], 1.0),
        (150.0, [100.0, 100.0], 1.5),
        (250.0, [100.0, 100.0, 100.0], 2.5),
        (100.0, [-50.0, 150.0], 2.0),
    ],
)
def test_payback_period(
    economic, initial_cost, cashflows, expected
):
    result = economic.payback_period(
        initial_cost, cashflows
    )
    assert result == pytest.approx(expected)


def test_unrecovered_investment(economic):
    result = economic.payback_period(
        1000.0, [100.0, 100.0]
    )
    assert np.isnan(result)


def test_discounted_payback(economic):
    result = economic.payback_period(
        100.0, [110.0], discount_rate=0.10
    )
    assert result == pytest.approx(1.0)


# ==========================================================
# HYDRAULIC INVERSE CONSISTENCY
# ==========================================================

@pytest.mark.parametrize("radius", [0.2, 1.0, 5.0, 20.0])
@pytest.mark.parametrize("multiplier", [1.0, 2.0, 5.0, 10.0])
def test_pressure_flow_inverse(
    uncertainty, radius, multiplier
):
    k = 0.822 * 9.869233e-16
    h = 50.0
    mu = 0.0003
    dp = 5e6

    q = uncertainty.radial_flow(
        k, h, mu, dp, radius, multiplier
    )

    recovered_dp = uncertainty.pressure_for_flow(
        q, k, h, mu, radius, multiplier
    )

    assert q > 0
    assert recovered_dp == pytest.approx(
        dp, rel=1e-12
    )


def test_homogeneous_radial_flow(uncertainty):
    k = 1e-15
    h = 50.0
    mu = 0.001
    dp = 1e6

    expected = (
        2 * np.pi * k * h * dp
        / (mu * np.log(500.0 / 0.1))
    )

    result = uncertainty.radial_flow(
        k, h, mu, dp, 1.0, 1.0
    )

    assert result == pytest.approx(expected)


# ==========================================================
# ENERGY CONVERSION AND BALANCE
# ==========================================================

def test_annual_energy_reference(uncertainty):
    heat, electricity = uncertainty.annual_energy(
        q=0.001,
        dp=1e6,
        delta_t=50.0,
        efficiency=0.8,
        capacity_factor=1.0,
    )

    # 209 kW thermal and 1.25 kW electrical
    # operating for 8760 hours.

    assert heat == pytest.approx(1830.84)
    assert electricity == pytest.approx(10.95)


def test_zero_flow_energy(uncertainty):
    heat, electricity = uncertainty.annual_energy(
        0.0, 5e6, 80.0, 0.75, 0.9
    )

    assert heat == 0.0
    assert electricity == 0.0


def test_zero_operating_hours(uncertainty):
    heat, electricity = uncertainty.annual_energy(
        0.001, 5e6, 80.0, 0.75, 0.0
    )

    assert heat == 0.0
    assert electricity == 0.0


# ==========================================================
# LIFETIME MODEL INTEGRATION
# ==========================================================

@pytest.fixture(scope="module")
def small_sample(uncertainty):
    return uncertainty.sample_parameters(64, 42)


@pytest.mark.parametrize(
    "mode", ["constant_pressure", "constant_flow"]
)
def test_no_stimulation_baseline(
    uncertainty, small_sample, mode
):
    result = uncertainty.evaluate_design(
        small_sample, 1.0, 1.0, mode
    )

    np.testing.assert_allclose(
        result["stimulation_cost_EUR"],
        0.0,
        atol=1e-8,
    )

    np.testing.assert_allclose(
        result["incremental_NPV_EUR"],
        0.0,
        atol=1e-6,
    )

    np.testing.assert_allclose(
        result["full_project_NPV_EUR"],
        result["baseline_NPV_EUR"],
        atol=1e-6,
        rtol=1e-10,
    )


@pytest.mark.parametrize(
    "mode", ["constant_pressure", "constant_flow"]
)
def test_lifetime_npv_identity(
    uncertainty, small_sample, mode
):
    result = uncertainty.evaluate_design(
        small_sample, 1.0, 5.0, mode
    )

    np.testing.assert_allclose(
        result["full_project_NPV_EUR"]
        - result["baseline_NPV_EUR"],
        result["incremental_NPV_EUR"],
        atol=1e-6,
        rtol=1e-10,
    )


def test_constant_pressure_heat_gain(
    uncertainty, small_sample
):
    result = uncertainty.evaluate_design(
        small_sample, 1.0, 5.0,
        "constant_pressure",
    )

    assert (
        result["year1_heat_MWh"]
        > result["year1_base_heat_MWh"]
    ).all()


def test_matched_flow_heat_conservation(
    uncertainty, small_sample
):
    result = uncertainty.evaluate_design(
        small_sample, 1.0, 5.0,
        "constant_flow",
    )

    np.testing.assert_allclose(
        result["year1_heat_MWh"],
        result["year1_base_heat_MWh"],
        rtol=1e-12,
    )

    assert (
        result["year1_electricity_MWh"]
        < result["year1_base_electricity_MWh"]
    ).all()


def test_invalid_operating_mode(
    uncertainty, small_sample
):
    with pytest.raises(ValueError):
        uncertainty.evaluate_design(
            small_sample, 1.0, 5.0, "invalid"
        )


# ==========================================================
# PARETO DOMINANCE
# ==========================================================

@pytest.fixture(scope="module")
def pareto():
    return load_module(
        "10e_pareto_optimization_audit.py",
        "geothermal_phase10e_extended_tests",
    )


@pytest.mark.parametrize(
    "a, b, expected",
    [
        ([1, 1], [2, 2], True),
        ([1, 2], [1, 3], True),
        ([1, 1], [1, 1], False),
        ([1, 3], [2, 2], False),
        ([3, 3], [2, 2], False),
        ([1, 2, 3, 4], [1, 2, 3, 5], True),
    ],
)
def test_pareto_dominance(pareto, a, b, expected):
    assert pareto.dominates(
        np.asarray(a, dtype=float),
        np.asarray(b, dtype=float),
    ) == expected


# ==========================================================
# PUBLIC DATA INTEGRITY
# ==========================================================

def test_public_dataset_checksum(project_root):
    import hashlib

    dataset = (
        project_root
        / "data"
        / "public"
        / "permeability_observations.csv"
    )

    expected = (
        "748e4376f47ca2e90be1f1fd2a3abca"
        "7898561d84a810daff1c747a1f3556bab"
    )

    actual = hashlib.sha256(
        dataset.read_bytes()
    ).hexdigest()

    assert actual == expected

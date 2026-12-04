
import numpy as np
import pandas as pd
import pytest

from conftest import load_module


@pytest.fixture(scope="module")
def history():
    return load_module(
        "06_permeability_history_integration.py",
        "geothermal_phase06_interpolation_tests",
    )


@pytest.fixture(scope="module")
def observations(history):
    return history.prepare_data()


@pytest.fixture(scope="module")
def interpolation_output(history, observations):
    result = history.interpolate_history(observations)

    if isinstance(result, tuple):
        return result[0]

    return result


@pytest.fixture(scope="module")
def productivity(history, interpolation_output):
    return history.calculate_productivity(
        interpolation_output
    )


PRESSURES = [
    800, 1500, 2200, 2900,
    3600, 4300, 5000, 5700,
]

HISTORIES = [5000, 7000]

METHODS = ["linear", "pchip"]


# ==========================================================
# INTERPOLATION OUTPUT STRUCTURE
# ==========================================================

def test_interpolation_record_count(
    interpolation_output,
):
    assert len(interpolation_output) == 3264


def test_interpolation_methods(
    interpolation_output,
):
    assert set(
        interpolation_output["method"]
    ) == set(METHODS)


def test_interpolation_history_count(
    interpolation_output,
):
    groups = interpolation_output.groupby([
        "history_psi",
        "measurement_pressure_psi",
    ])

    assert groups.ngroups == 16


def test_unique_interpolation_keys(
    interpolation_output,
):
    keys = [
        "history_psi",
        "measurement_pressure_psi",
        "rest_time_hr",
        "method",
    ]

    assert not interpolation_output.duplicated(
        keys
    ).any()


def test_positive_finite_interpolation(
    interpolation_output,
):
    ratios = interpolation_output[
        "k_ratio"
    ].to_numpy()

    assert np.isfinite(ratios).all()
    assert (ratios > 0).all()


# ==========================================================
# NO EXTRAPOLATION
# ==========================================================

@pytest.mark.parametrize(
    "pressure, lower, upper",
    [
        (5000, 26, 381),
        (7000, 96, 730),
    ],
)
@pytest.mark.parametrize("method", METHODS)
def test_interpolation_time_domain(
    interpolation_output,
    pressure,
    lower,
    upper,
    method,
):
    selected = interpolation_output.loc[
        (
            interpolation_output["history_psi"]
            == pressure
        )
        & (
            interpolation_output["method"]
            == method
        )
    ]

    times = selected["rest_time_hr"]

    assert len(times) > 0
    assert times.min() == pytest.approx(lower)
    assert times.max() == pytest.approx(upper)

    assert (times >= lower).all()
    assert (times <= upper).all()


def test_no_zero_time_extrapolation(
    interpolation_output,
):
    assert (
        interpolation_output["rest_time_hr"] > 0
    ).all()


# ==========================================================
# MEASURED ANCHOR REPRODUCTION
# ==========================================================

@pytest.mark.parametrize("history_psi", HISTORIES)
@pytest.mark.parametrize("pressure", PRESSURES)
@pytest.mark.parametrize("method", METHODS)
def test_measured_anchor_reproduction(
    observations,
    interpolation_output,
    history_psi,
    pressure,
    method,
):
    observed = observations.loc[
        (
            observations["stage"]
            == f"rest_after_{history_psi}psi"
        )
        & (
            observations["pressure_psi"]
            == pressure
        )
    ].sort_values("rest_time_hr")

    predicted = interpolation_output.loc[
        (
            interpolation_output["history_psi"]
            == history_psi
        )
        & (
            interpolation_output[
                "measurement_pressure_psi"
            ] == pressure
        )
        & (
            interpolation_output["method"]
            == method
        )
        & (
            interpolation_output[
                "is_measured_time"
            ]
        )
    ].sort_values("rest_time_hr")

    assert len(observed) == 3
    assert len(predicted) == 3

    np.testing.assert_allclose(
        predicted["rest_time_hr"],
        observed["rest_time_hr"],
        atol=1e-10,
        rtol=0,
    )

    np.testing.assert_allclose(
        predicted["k_ratio"],
        observed["k_ratio"],
        atol=1e-12,
        rtol=1e-12,
    )


# ==========================================================
# BOUNDED INTERPOLATION
# ==========================================================

@pytest.mark.parametrize("history_psi", HISTORIES)
@pytest.mark.parametrize("pressure", PRESSURES)
@pytest.mark.parametrize("method", METHODS)
def test_interpolation_bounded_by_observations(
    observations,
    interpolation_output,
    history_psi,
    pressure,
    method,
):
    observed = observations.loc[
        (
            observations["stage"]
            == f"rest_after_{history_psi}psi"
        )
        & (
            observations["pressure_psi"]
            == pressure
        ),
        "k_ratio",
    ]

    predicted = interpolation_output.loc[
        (
            interpolation_output["history_psi"]
            == history_psi
        )
        & (
            interpolation_output[
                "measurement_pressure_psi"
            ] == pressure
        )
        & (
            interpolation_output["method"]
            == method
        ),
        "k_ratio",
    ]

    assert len(observed) == 3
    assert len(predicted) > 3

    assert (
        predicted >= observed.min() - 1e-12
    ).all()

    assert (
        predicted <= observed.max() + 1e-12
    ).all()


# ==========================================================
# INDEPENDENT LINEAR INTERPOLATION BENCHMARK
# ==========================================================

@pytest.mark.parametrize("history_psi", HISTORIES)
@pytest.mark.parametrize("pressure", PRESSURES)
def test_linear_interpolation_reference(
    observations,
    interpolation_output,
    history_psi,
    pressure,
):
    observed = observations.loc[
        (
            observations["stage"]
            == f"rest_after_{history_psi}psi"
        )
        & (
            observations["pressure_psi"]
            == pressure
        )
    ].sort_values("rest_time_hr")

    predicted = interpolation_output.loc[
        (
            interpolation_output["history_psi"]
            == history_psi
        )
        & (
            interpolation_output[
                "measurement_pressure_psi"
            ] == pressure
        )
        & (
            interpolation_output["method"]
            == "linear"
        )
    ]

    x = observed["rest_time_hr"].to_numpy()
    y = observed["k_ratio"].to_numpy()

    t = predicted["rest_time_hr"].to_numpy()

    segment = np.searchsorted(
        x, t, side="right"
    ) - 1

    segment = np.clip(
        segment, 0, len(x) - 2
    )

    fraction = (
        (t - x[segment])
        / (x[segment + 1] - x[segment])
    )

    expected = (
        y[segment]
        + fraction
        * (y[segment + 1] - y[segment])
    )

    np.testing.assert_allclose(
        predicted["k_ratio"],
        expected,
        atol=1e-12,
        rtol=1e-12,
    )


# ==========================================================
# PRODUCTIVITY INTEGRATION
# ==========================================================

def test_interpolated_productivity_count(
    productivity,
):
    assert len(productivity) == 13056


def test_productivity_radius_levels(productivity):
    assert set(
        productivity["altered_radius_m"]
    ) == {0.2, 1.0, 5.0, 20.0}


def test_finite_positive_flow(productivity):
    flow = productivity[
        "flow_rate_m3_day"
    ].to_numpy()

    assert np.isfinite(flow).all()
    assert (flow > 0).all()


def test_analytical_skin_reference(productivity):
    ratio = productivity["k_ratio"].to_numpy()

    radius = productivity[
        "altered_radius_m"
    ].to_numpy()

    expected = (
        (1.0 / ratio - 1.0)
        * np.log(radius / 0.1)
    )

    np.testing.assert_allclose(
        productivity["skin_factor"],
        expected,
        rtol=1e-10,
        atol=1e-12,
    )


def test_analytical_productivity_reference(
    productivity,
):
    logarithmic_radius = np.log(500.0 / 0.1)

    expected = (
        logarithmic_radius
        / (
            logarithmic_radius
            + productivity["skin_factor"]
        )
    )

    np.testing.assert_allclose(
        productivity["productivity_ratio"],
        expected,
        rtol=1e-10,
        atol=1e-12,
    )


def test_productivity_percentage_identity(
    productivity,
):
    expected = 100.0 * (
        productivity["productivity_ratio"] - 1.0
    )

    np.testing.assert_allclose(
        productivity["productivity_change_pct"],
        expected,
        rtol=1e-10,
        atol=1e-12,
    )


# ==========================================================
# FINITE VOLUME CROSS-VERIFICATION
# ==========================================================

@pytest.fixture(scope="module")
def fvm_results(history, productivity):
    return history.verify_with_fvm(
        productivity
    )


def test_fvm_crosscheck_count(fvm_results):
    assert len(fvm_results) == 192


def test_fvm_relative_flow_error(fvm_results):
    errors = fvm_results[
        "relative_error"
    ].to_numpy()

    assert np.isfinite(errors).all()
    assert (np.abs(errors) < 1e-8).all()


def test_fvm_mass_conservation(fvm_results):
    errors = fvm_results[
        "mass_balance_error"
    ].to_numpy()

    assert np.isfinite(errors).all()
    assert (np.abs(errors) < 1e-8).all()

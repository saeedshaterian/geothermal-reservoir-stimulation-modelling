
import numpy as np
import pytest

from conftest import load_module


@pytest.fixture(scope="module")
def history():
    return load_module(
        "06_permeability_history_integration.py",
        "geothermal_phase06_tests",
    )


@pytest.fixture(scope="module")
def observations(history):
    return history.prepare_data()


# ==========================================================
# EXPERIMENTAL DATA INTEGRITY
# ==========================================================

def test_observation_count(observations):
    assert len(observations) == 72


def test_single_sample(observations):
    assert set(observations["sample"]) == {"B9"}


def test_measurement_pressure_levels(observations):
    expected = {
        800, 1500, 2200, 2900,
        3600, 4300, 5000, 5700,
    }

    assert set(
        observations["pressure_psi"]
    ) == expected


def test_positive_permeability(observations):
    values = observations["permeability_mD"]

    assert np.isfinite(values).all()
    assert (values > 0).all()


def test_positive_permeability_ratios(observations):
    ratios = observations["k_ratio"]

    assert np.isfinite(ratios).all()
    assert (ratios > 0).all()


def test_unique_experimental_keys(observations):
    keys = [
        "sample",
        "stage",
        "pressure_psi",
        "rest_time_hr",
    ]

    assert not observations.duplicated(keys).any()


# ==========================================================
# PRESSURE-MATCHED BASELINE
# ==========================================================

def test_initial_permeability_ratio(observations):
    baseline = observations.loc[
        observations["stage"] == "initial_loading"
    ]

    assert len(baseline) == 8

    np.testing.assert_allclose(
        baseline["k_ratio"],
        1.0,
        rtol=1e-12,
        atol=1e-12,
    )


@pytest.mark.parametrize(
    "stage, rest_time, expected_k",
    [
        ("initial_loading", 0, 0.822),
        ("5000psi_loading", 0, 0.534),
        ("rest_after_5000psi", 26, 0.675),
        ("rest_after_5000psi", 294, 0.569),
        ("rest_after_5000psi", 381, 0.567),
        ("7000psi_loading", 0, 0.445),
        ("rest_after_7000psi", 96, 0.558),
        ("rest_after_7000psi", 197, 0.572),
        ("rest_after_7000psi", 730, 0.589),
    ],
)
def test_reference_permeability(
    observations,
    stage,
    rest_time,
    expected_k,
):
    selected = observations.loc[
        (observations["stage"] == stage)
        & (observations["rest_time_hr"] == rest_time)
        & (observations["pressure_psi"] == 5700)
    ]

    assert len(selected) == 1

    actual = selected["permeability_mD"].iloc[0]

    assert actual == pytest.approx(
        expected_k,
        abs=1e-12,
    )

    assert selected["k_ratio"].iloc[0] == pytest.approx(
        expected_k / 0.822,
        rel=1e-12,
    )


# ==========================================================
# RECOVERY TIME DOMAINS
# ==========================================================

@pytest.mark.parametrize(
    "history_pressure, expected_times",
    [
        (5000, {26, 294, 381}),
        (7000, {96, 197, 730}),
    ],
)
def test_recovery_measurement_times(
    observations,
    history_pressure,
    expected_times,
):
    stage = f"rest_after_{history_pressure}psi"

    selected = observations.loc[
        observations["stage"] == stage
    ]

    assert len(selected) == 24

    assert set(
        selected["rest_time_hr"]
    ) == expected_times

    counts = selected.groupby(
        "pressure_psi"
    ).size()

    assert (counts == 3).all()


# ==========================================================
# OBSERVED PERMEABILITY HISTORY
# ==========================================================

def test_nonmonotonic_5000psi_recovery(
    observations,
):
    selected = observations.loc[
        (
            observations["stage"]
            == "rest_after_5000psi"
        )
        & (observations["pressure_psi"] == 5700)
    ].sort_values("rest_time_hr")

    values = selected[
        "permeability_mD"
    ].to_numpy()

    assert len(values) == 3
    assert values[0] > values[1]
    assert values[1] > values[2]


def test_7000psi_recovery_trend(observations):
    selected = observations.loc[
        (
            observations["stage"]
            == "rest_after_7000psi"
        )
        & (observations["pressure_psi"] == 5700)
    ].sort_values("rest_time_hr")

    values = selected[
        "permeability_mD"
    ].to_numpy()

    assert len(values) == 3
    assert (np.diff(values) > 0).all()


def test_7000psi_permeability_loss(observations):
    selected = observations.loc[
        (
            observations["stage"]
            == "7000psi_loading"
        )
        & (observations["pressure_psi"] == 5700)
    ]

    ratio = selected["k_ratio"].iloc[0]

    loss_pct = 100.0 * (1.0 - ratio)

    assert loss_pct == pytest.approx(
        45.8637469586,
        abs=1e-8,
    )


def test_residual_permeability_loss(observations):
    selected = observations.loc[
        (
            observations["stage"]
            == "rest_after_7000psi"
        )
        & (observations["pressure_psi"] == 5700)
        & (observations["rest_time_hr"] == 730)
    ]

    ratio = selected["k_ratio"].iloc[0]

    loss_pct = 100.0 * (1.0 - ratio)

    assert loss_pct == pytest.approx(
        28.3454987835,
        abs=1e-8,
    )


# ==========================================================
# HYDRAULIC RESPONSE
# ==========================================================

@pytest.fixture(scope="module")
def productivity(history, observations):
    return history.measured_stage_response(
        observations
    )


def test_productivity_scenario_count(productivity):
    assert len(productivity) == 288


def test_altered_radius_levels(productivity):
    assert set(
        productivity["altered_radius_m"]
    ) == {0.2, 1.0, 5.0, 20.0}


def test_positive_productivity(productivity):
    values = productivity["productivity_ratio"]

    assert np.isfinite(values).all()
    assert (values > 0).all()


def test_baseline_productivity(productivity):
    baseline = productivity.loc[
        productivity["stage"] == "initial_loading"
    ]

    assert len(baseline) == 32

    np.testing.assert_allclose(
        baseline["productivity_ratio"],
        1.0,
        atol=1e-12,
    )


def test_baseline_skin(productivity):
    baseline = productivity.loc[
        productivity["stage"] == "initial_loading"
    ]

    np.testing.assert_allclose(
        baseline["skin_factor"],
        0.0,
        atol=1e-12,
    )


def test_productivity_change_consistency(productivity):
    expected = 100.0 * (
        productivity["productivity_ratio"] - 1.0
    )

    np.testing.assert_allclose(
        productivity["productivity_change_pct"],
        expected,
        rtol=1e-12,
        atol=1e-12,
    )


def test_damage_radius_response(productivity):
    selected = productivity.loc[
        (
            productivity["stage"]
            == "7000psi_loading"
        )
        & (
            productivity["measurement_pressure_psi"]
            == 5700
        )
    ].sort_values("altered_radius_m")

    assert len(selected) == 4

    assert (
        np.diff(
            selected["skin_factor"].to_numpy()
        ) > 0
    ).all()

    assert (
        np.diff(
            selected["productivity_ratio"].to_numpy()
        ) < 0
    ).all()


def test_recovery_improves_productivity(productivity):
    selected = productivity.loc[
        (
            productivity["measurement_pressure_psi"]
            == 5700
        )
        & (productivity["altered_radius_m"] == 1.0)
    ]

    damaged = selected.loc[
        selected["stage"] == "7000psi_loading",
        "productivity_ratio",
    ].iloc[0]

    recovered = selected.loc[
        (
            selected["stage"]
            == "rest_after_7000psi"
        )
        & (selected["rest_time_hr"] == 730),
        "productivity_ratio",
    ].iloc[0]

    assert 0 < damaged < recovered < 1.0

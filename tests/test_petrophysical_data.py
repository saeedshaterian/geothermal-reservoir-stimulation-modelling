
import numpy as np
import pandas as pd
import pytest


@pytest.fixture(scope="module")
def data(project_root):

    path = (
        project_root
        / "data"
        / "processed"
        / "reconciled_permeability.csv"
    )

    return pd.read_csv(path)


def test_required_columns(data):

    required = {
        "sample",
        "pressure_psi",
        "stage",
        "rest_time_hr",
        "permeability_mD",
    }

    assert required.issubset(data.columns)


def test_expected_observation_count(data):

    assert len(data) == 72


def test_single_sample_identity(data):

    assert set(data["sample"]) == {"B9"}


def test_positive_finite_permeability(data):

    values = data["permeability_mD"].to_numpy()

    assert np.isfinite(values).all()
    assert (values > 0).all()


def test_unique_experimental_keys(data):

    keys = [
        "sample",
        "stage",
        "pressure_psi",
        "rest_time_hr",
    ]

    assert not data.duplicated(keys).any()


def test_measurement_pressure_grid(data):

    expected = [
        800, 1500, 2200, 2900,
        3600, 4300, 5000, 5700,
    ]

    actual = sorted(
        data["pressure_psi"].unique()
    )

    assert actual == expected


def test_complete_experimental_grid(data):

    counts = data.groupby(
        ["stage", "rest_time_hr"]
    ).size()

    assert len(counts) == 9
    assert (counts == 8).all()


@pytest.mark.parametrize(
    "stage,time_hr,expected",
    [
        ("initial_loading", 0, 0.822),
        ("5000psi_loading", 0, 0.534),
        ("7000psi_loading", 0, 0.445),
        ("rest_after_5000psi", 26, 0.675),
        ("rest_after_5000psi", 294, 0.569),
        ("rest_after_5000psi", 381, 0.567),
        ("rest_after_7000psi", 96, 0.558),
        ("rest_after_7000psi", 197, 0.572),
        ("rest_after_7000psi", 730, 0.589),
    ],
)
def test_reference_permeability(
    data,
    stage,
    time_hr,
    expected,
):

    selected = data.loc[
        (data["stage"] == stage)
        & (data["rest_time_hr"] == time_hr)
        & (data["pressure_psi"] == 5700)
    ]

    assert len(selected) == 1

    actual = selected[
        "permeability_mD"
    ].iloc[0]

    assert actual == pytest.approx(
        expected,
        abs=1e-10,
    )


def test_reference_damage_fraction():

    initial = 0.822
    damaged = 0.445

    loss = 1 - damaged / initial

    assert loss == pytest.approx(
        0.4586374696,
        abs=1e-9,
    )


def test_reference_residual_damage():

    initial = 0.822
    recovered = 0.589

    loss = 1 - recovered / initial

    assert loss == pytest.approx(
        0.2834549878,
        abs=1e-9,
    )

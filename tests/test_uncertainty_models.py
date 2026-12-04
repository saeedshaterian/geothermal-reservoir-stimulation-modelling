
import numpy as np
import pandas as pd
import pytest


def test_sampling_reproducibility(uncertainty):

    a = uncertainty.sample_parameters(
        256,
        42,
    )

    b = uncertainty.sample_parameters(
        256,
        42,
    )

    pd.testing.assert_frame_equal(a, b)


def test_sampling_seed_response(uncertainty):

    a = uncertainty.sample_parameters(
        256,
        42,
    )

    b = uncertainty.sample_parameters(
        256,
        43,
    )

    assert not a.equals(b)


def test_sample_count(uncertainty):

    samples = uncertainty.sample_parameters(
        512,
        42,
    )

    assert len(samples) == 512


def test_parameter_bounds(uncertainty):

    samples = uncertainty.sample_parameters(
        512,
        42,
    )

    for name, bounds in (
        uncertainty.PARAMETERS.items()
    ):

        lower, mode, upper = bounds

        values = samples[name].to_numpy()

        assert np.isfinite(values).all()

        assert (values >= lower).all()
        assert (values <= upper).all()


def test_reference_stimulation_cost(
    uncertainty,
):

    actual = uncertainty.stimulation_cost(
        1.0,
        5.0,
        1.0,
        0.7,
    )

    assert actual == pytest.approx(
        75000,
        abs=1e-8,
    )


@pytest.mark.parametrize(
    "radius",
    [0.2, 1.0, 5.0, 20.0],
)
def test_no_stimulation_cost(
    uncertainty,
    radius,
):

    actual = uncertainty.stimulation_cost(
        radius,
        1.0,
        1.0,
        0.7,
    )

    assert actual == pytest.approx(
        0.0,
        abs=1e-10,
    )


def test_stimulation_cost_radius_response(
    uncertainty,
):

    costs = [
        uncertainty.stimulation_cost(
            radius,
            5.0,
            1.0,
            0.7,
        )
        for radius in [0.2, 1.0, 5.0, 20.0]
    ]

    assert all(
        right > left
        for left, right in zip(
            costs[:-1],
            costs[1:],
        )
    )


def test_stimulation_cost_multiplier_response(
    uncertainty,
):

    costs = [
        uncertainty.stimulation_cost(
            1.0,
            multiplier,
            1.0,
            0.7,
        )
        for multiplier in [2.0, 5.0, 10.0]
    ]

    assert all(
        right > left
        for left, right in zip(
            costs[:-1],
            costs[1:],
        )
    )


@pytest.mark.parametrize(
    "alpha,beta",
    [
        (0.5, 0.3),
        (1.0, 0.7),
        (2.0, 1.2),
    ],
)
def test_reference_cost_exponent_invariance(
    uncertainty,
    alpha,
    beta,
):

    cost = uncertainty.stimulation_cost(
        1.0,
        5.0,
        alpha,
        beta,
    )

    assert cost == pytest.approx(
        75000,
        abs=1e-8,
    )

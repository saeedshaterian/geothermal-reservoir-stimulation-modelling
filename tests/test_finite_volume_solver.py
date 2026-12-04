
import math

import numpy as np
import pytest


def independent_flow_rate(
    solver,
    multiplier,
    radius,
):
    """Independent two-zone Darcy resistance solution."""

    k0 = solver.K0
    ks = k0 * multiplier

    resistance = (
        math.log(radius / solver.RW) / ks
        + math.log(solver.RE / radius) / k0
    )

    return (
        2
        * math.pi
        * solver.H
        * solver.DP
        / (solver.MU * resistance)
    )


@pytest.mark.parametrize(
    "multiplier",
    [0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
)
@pytest.mark.parametrize(
    "radius",
    [0.2, 1.0, 5.0, 20.0],
)
def test_fvm_against_independent_solution(
    solver,
    multiplier,
    radius,
):

    expected = independent_flow_rate(
        solver,
        multiplier,
        radius,
    )

    result = solver.solve_radial_fvm(
        160,
        solver.K0 * multiplier,
        radius,
        "log_integrated",
    )

    assert result[
        "q_well_m3_s"
    ] == pytest.approx(
        expected,
        rel=1e-8,
        abs=1e-15,
    )


@pytest.mark.parametrize(
    "multiplier",
    [0.1, 1.0, 10.0],
)
def test_global_mass_conservation(
    solver,
    multiplier,
):

    result = solver.solve_radial_fvm(
        160,
        solver.K0 * multiplier,
        1.0,
        "log_integrated",
    )

    assert result["mass_balance_error"] < 1e-8

    assert result[
        "q_well_m3_s"
    ] == pytest.approx(
        result["q_outer_m3_s"],
        rel=1e-8,
    )


def test_monotonic_pressure(solver):

    result = solver.solve_radial_fvm(
        160,
        solver.K0 * 0.5,
        1.0,
        "log_integrated",
    )

    assert bool(result["monotonic_pressure"])


def test_pressure_within_boundary_limits(solver):

    result = solver.solve_radial_fvm(
        160,
        solver.K0 * 5,
        1.0,
        "log_integrated",
    )

    pressure = np.asarray(
        result["pressure"]
    )

    assert np.isfinite(pressure).all()

    assert pressure.min() >= solver.PW - 1e-6
    assert pressure.max() <= solver.PE + 1e-6


@pytest.mark.parametrize(
    "multiplier",
    [0.1, 1.0, 10.0],
)
def test_standard_grid_convergence(
    solver,
    multiplier,
):

    errors = []

    for n in [40, 80, 160, 320]:

        result = solver.solve_radial_fvm(
            n,
            solver.K0 * multiplier,
            1.0,
            "standard",
        )

        expected = independent_flow_rate(
            solver,
            multiplier,
            1.0,
        )

        error = abs(
            result["q_well_m3_s"] - expected
        ) / expected

        errors.append(error)

    assert all(
        fine < coarse
        for coarse, fine in zip(
            errors[:-1],
            errors[1:],
        )
    )

    order = math.log(
        errors[-2] / errors[-1]
    ) / math.log(2)

    assert 1.8 < order < 2.2


def test_stimulation_flow_response(solver):

    flows = []

    for multiplier in [0.5, 1.0, 2.0, 5.0, 10.0]:

        result = solver.solve_radial_fvm(
            160,
            solver.K0 * multiplier,
            1.0,
            "log_integrated",
        )

        flows.append(
            result["q_well_m3_s"]
        )

    assert all(
        right > left
        for left, right in zip(
            flows[:-1],
            flows[1:],
        )
    )

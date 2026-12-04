
import numpy as np
import pytest


# ==========================================================
# PHASE 14C-10
# HYDRAULIC CORE AND INPUT VALIDATION
# ==========================================================


# ==========================================================
# INDEPENDENT RADIAL FLOW BENCHMARK
# ==========================================================

MD_TO_M2 = 9.869233e-16

RW = 0.1
RE = 500.0
H = 50.0
MU = 0.0003
DP = 5e6


def independent_radial_flow(
    reservoir_k_mD,
    altered_k_mD,
    altered_radius_m,
):
    """Calculate radial flow using independent resistance equations."""

    k_reservoir = reservoir_k_mD * MD_TO_M2
    k_altered = altered_k_mD * MD_TO_M2

    inner_resistance = (
        np.log(altered_radius_m / RW)
        / k_altered
    )

    outer_resistance = (
        np.log(RE / altered_radius_m)
        / k_reservoir
    )

    return (
        2.0 * np.pi * H * DP
        / (
            MU
            * (
                inner_resistance
                + outer_resistance
            )
        )
    )


# ==========================================================
# RADIAL FLOW AND SKIN FACTOR VERIFICATION
# 24 PARAMETERIZED TEST CASES
# ==========================================================

@pytest.mark.parametrize(
    "ratio",
    [0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
)
@pytest.mark.parametrize(
    "radius",
    [0.2, 1.0, 5.0, 20.0],
)
def test_radial_flow_independent_reference(
    radial,
    ratio,
    radius,
):
    k0 = 0.822
    ks = k0 * ratio

    expected_flow = independent_radial_flow(
        k0,
        ks,
        radius,
    )

    expected_skin = (
        (k0 / ks - 1.0)
        * np.log(radius / RW)
    )

    # The production function returns:
    # (flow_rate_m3_s, skin_factor)

    actual_flow, actual_skin = (
        radial.radial_flow_rate(
            k0,
            ks,
            radius,
        )
    )

    assert np.isfinite(actual_flow)
    assert np.isfinite(actual_skin)
    assert actual_flow > 0.0

    assert actual_flow == pytest.approx(
        expected_flow,
        rel=1e-10,
        abs=1e-15,
    )

    assert actual_skin == pytest.approx(
        expected_skin,
        rel=1e-10,
        abs=1e-12,
    )


# ==========================================================
# INDEPENDENT HYDRAULIC RESISTANCE VERIFICATION
# 24 PARAMETERIZED TEST CASES
# ==========================================================

@pytest.mark.parametrize(
    "ratio",
    [0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
)
@pytest.mark.parametrize(
    "radius",
    [0.2, 1.0, 5.0, 20.0],
)
def test_resistance_flow_independent_reference(
    radial,
    ratio,
    radius,
):
    k0 = 0.822
    ks = k0 * ratio

    expected = independent_radial_flow(
        k0,
        ks,
        radius,
    )

    actual = radial.resistance_flow_rate(
        k0,
        ks,
        radius,
    )

    assert actual == pytest.approx(
        expected,
        rel=1e-10,
        abs=1e-15,
    )


# ==========================================================
# RADIAL FLOW LIMITING CASES
# 2 TEST CASES
# ==========================================================

def test_zero_altered_zone(radial):
    """
    When the altered radius equals the well radius,
    altered-zone permeability must not affect flow.
    """

    expected_flow = independent_radial_flow(
        0.822,
        0.822,
        RW,
    )

    actual_flow, actual_skin = (
        radial.radial_flow_rate(
            0.822,
            0.001,
            RW,
        )
    )

    assert np.isfinite(actual_flow)
    assert np.isfinite(actual_skin)

    assert actual_flow == pytest.approx(
        expected_flow,
        rel=1e-10,
        abs=1e-15,
    )

    assert actual_skin == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_fully_altered_reservoir(radial):
    """
    When the altered radius equals the outer radius,
    flow must correspond to the altered permeability.
    """

    expected_flow = independent_radial_flow(
        4.11,
        4.11,
        RE,
    )

    expected_skin = (
        (0.822 / 4.11 - 1.0)
        * np.log(RE / RW)
    )

    actual_flow, actual_skin = (
        radial.radial_flow_rate(
            0.822,
            4.11,
            RE,
        )
    )

    assert np.isfinite(actual_flow)
    assert np.isfinite(actual_skin)

    assert actual_flow == pytest.approx(
        expected_flow,
        rel=1e-10,
        abs=1e-15,
    )

    assert actual_skin == pytest.approx(
        expected_skin,
        rel=1e-10,
        abs=1e-12,
    )


# ==========================================================
# SKIN FACTOR INVALID INPUTS
# 5 PARAMETERIZED TEST CASES
# ==========================================================

@pytest.mark.parametrize(
    "k0, ks, radius, rw",
    [
        (0.0, 0.822, 1.0, 0.1),
        (-0.822, 0.822, 1.0, 0.1),
        (0.822, 0.0, 1.0, 0.1),
        (0.822, -0.822, 1.0, 0.1),
        (0.822, 0.822, 0.05, 0.1),
    ],
)
def test_skin_rejects_invalid_inputs(
    radial,
    k0,
    ks,
    radius,
    rw,
):
    with pytest.raises(ValueError):
        radial.hawkins_skin(
            k0,
            ks,
            radius,
            rw,
        )


# ==========================================================
# THERMAL MODEL INVALID INPUTS
# 7 PARAMETERIZED TEST CASES
# ==========================================================

@pytest.mark.parametrize(
    "overrides",
    [
        {"flow_m3_day": -1.0},
        {"production_temperature": 30.0},
        {"pump_efficiency": 0.0},
        {"pump_efficiency": 1.1},
        {"capacity_factor": -0.1},
        {"capacity_factor": 1.1},
        {"pumping_pressure_pa": -1e6},
    ],
)
def test_thermal_rejects_invalid_inputs(
    thermal,
    overrides,
):
    parameters = {
        "flow_m3_day": 43.0894634524,
        "production_temperature": 120.0,
        "injection_temperature": 40.0,
        "pump_efficiency": 0.75,
        "capacity_factor": 0.9,
        "pumping_pressure_pa": 5e6,
    }

    parameters.update(overrides)

    with pytest.raises(ValueError):
        thermal.thermal_performance(
            **parameters
        )


# ==========================================================
# RADIAL MESH GEOMETRIC CONSISTENCY
# 4 PARAMETERIZED TEST CASES
# ==========================================================

@pytest.mark.parametrize(
    "radius",
    [0.2, 1.0, 5.0, 20.0],
)
def test_mesh_interface_alignment(
    solver,
    radius,
):
    faces, centers = solver.create_radial_mesh(
        160,
        radius,
    )

    faces = np.asarray(faces)
    centers = np.asarray(centers)

    assert len(faces) == 161
    assert len(centers) == 160

    assert faces[0] == pytest.approx(RW)
    assert faces[-1] == pytest.approx(RE)

    assert (np.diff(faces) > 0).all()

    assert np.isclose(
        faces,
        radius,
        rtol=1e-12,
        atol=1e-12,
    ).any()

    assert (centers > faces[:-1]).all()
    assert (centers < faces[1:]).all()


# ==========================================================
# STIMULATION COST INVALID INPUTS
# 3 PARAMETERIZED TEST CASES
# ==========================================================

@pytest.mark.parametrize(
    "radius, multiplier",
    [
        (1.0, 0.5),
        (0.05, 5.0),
        (501.0, 5.0),
    ],
)
def test_stimulation_cost_invalid_inputs(
    uncertainty,
    radius,
    multiplier,
):
    with pytest.raises(ValueError):
        uncertainty.stimulation_cost(
            radius,
            multiplier,
            1.0,
            0.7,
        )


# ==========================================================
# END OF TEST MODULE
# TOTAL: 69 PARAMETERIZED TEST CASES
# ==========================================================

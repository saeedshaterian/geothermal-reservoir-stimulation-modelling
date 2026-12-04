
import pytest


def calculate_reference(
    flow=43.089463452375654,
    tprod=120,
    tinj=40,
    efficiency=0.75,
    capacity_factor=0.9,
    pressure=5e6,
):

    q = flow / 86400

    mass_flow = 1000 * q

    thermal_kw = (
        mass_flow
        * 4180
        * (tprod - tinj)
        / 1000
    )

    pump_kw = (
        q * pressure
        / efficiency
        / 1000
    )

    return {
        "mass_flow_kg_s": mass_flow,
        "thermal_power_kW": thermal_kw,
        "pump_power_kW": pump_kw,
        "annual_heat_MWh": (
            thermal_kw
            * 8760
            * capacity_factor
            / 1000
        ),
        "annual_pump_electricity_MWh": (
            pump_kw
            * 8760
            * capacity_factor
            / 1000
        ),
        "heat_to_pump_power_ratio": (
            thermal_kw / pump_kw
        ),
    }


@pytest.mark.parametrize(
    "flow",
    [10.0, 43.089463452375654, 100.0],
)
@pytest.mark.parametrize(
    "tprod",
    [80, 120, 160],
)
def test_thermal_reference(
    thermal,
    flow,
    tprod,
):

    expected = calculate_reference(
        flow=flow,
        tprod=tprod,
    )

    actual = thermal.thermal_performance(
        flow,
        tprod,
        40,
        0.75,
        0.9,
        5e6,
    )

    for key, value in expected.items():

        assert actual[key] == pytest.approx(
            value,
            rel=1e-10,
        )


def test_linear_flow_scaling(thermal):

    a = thermal.thermal_performance(
        40, 120, 40, 0.75, 0.9, 5e6
    )

    b = thermal.thermal_performance(
        80, 120, 40, 0.75, 0.9, 5e6
    )

    assert b[
        "thermal_power_kW"
    ] == pytest.approx(
        2 * a["thermal_power_kW"]
    )

    assert b[
        "pump_power_kW"
    ] == pytest.approx(
        2 * a["pump_power_kW"]
    )


def test_pump_efficiency_response(thermal):

    low = thermal.thermal_performance(
        40, 120, 40, 0.6, 0.9, 5e6
    )

    high = thermal.thermal_performance(
        40, 120, 40, 0.85, 0.9, 5e6
    )

    assert high["pump_power_kW"] < low[
        "pump_power_kW"
    ]

    assert high[
        "thermal_power_kW"
    ] == pytest.approx(
        low["thermal_power_kW"]
    )


def test_capacity_factor_response(thermal):

    a = thermal.thermal_performance(
        40, 120, 40, 0.75, 0.8, 5e6
    )

    b = thermal.thermal_performance(
        40, 120, 40, 0.75, 0.9, 5e6
    )

    assert b[
        "annual_heat_MWh"
    ] == pytest.approx(
        a["annual_heat_MWh"] * 0.9 / 0.8
    )

    assert b[
        "thermal_power_kW"
    ] == pytest.approx(
        a["thermal_power_kW"]
    )


import pytest


@pytest.mark.parametrize(
    "lifetime",
    [1, 15, 20, 30],
)
@pytest.mark.parametrize(
    "discount",
    [0.0, 0.04, 0.07, 0.10],
)
@pytest.mark.parametrize(
    "decline",
    [0.0, 0.01, 0.03],
)
def test_present_value_factor(
    economic,
    lifetime,
    discount,
    decline,
):

    expected = sum(
        (1 - decline) ** (year - 1)
        / (1 + discount) ** year
        for year in range(1, lifetime + 1)
    )

    actual = economic.present_value_factor(
        lifetime,
        discount,
        decline,
    )

    assert actual == pytest.approx(
        expected,
        rel=1e-10,
    )


def test_reference_full_project_npv(economic):

    annual_heat = 1314.83188779
    annual_electricity = 26.21275693

    capex = 1500000
    fixed_opex = 30000

    cashflow = (
        annual_heat * 70
        - annual_electricity * 150
        - fixed_opex
    )

    expected_npv = -capex + sum(
        cashflow / 1.07 ** year
        for year in range(1, 21)
    )

    actual = economic.full_project_economics(
        annual_heat,
        annual_electricity,
        capex,
        0,
        70,
        150,
        20,
        0.07,
        0.0,
    )

    assert actual[
        "full_project_NPV_EUR"
    ] == pytest.approx(
        expected_npv,
        rel=1e-9,
    )


def test_reference_lcoh(economic):

    heat = 1314.83188779
    electricity = 26.21275693

    discount_factor = sum(
        1 / 1.07 ** year
        for year in range(1, 21)
    )

    discounted_cost = (
        1500000
        + (
            30000
            + electricity * 150
        ) * discount_factor
    )

    discounted_heat = (
        heat * discount_factor
    )

    expected = (
        discounted_cost
        / discounted_heat
    )

    actual = economic.full_project_economics(
        heat,
        electricity,
        1500000,
        0,
        70,
        150,
        20,
        0.07,
        0.0,
    )

    assert actual[
        "LCOH_EUR_MWh"
    ] == pytest.approx(
        expected,
        rel=1e-9,
    )


def test_incremental_npv_identity(economic):

    baseline = economic.full_project_economics(
        1314.83188779,
        26.21275693,
        1500000,
        0,
        70,
        150,
        20,
        0.07,
        0.0,
    )

    stimulated = economic.full_project_economics(
        1677.673,
        33.44643,
        1500000,
        75000,
        70,
        150,
        20,
        0.07,
        0.0,
    )

    incremental = economic.incremental_economics(
        1314.83188779,
        26.21275693,
        1677.673,
        33.44643,
        75000,
        70,
        150,
        20,
        0.07,
        0.0,
    )

    expected = (
        stimulated["full_project_NPV_EUR"]
        - baseline["full_project_NPV_EUR"]
    )

    assert incremental[
        "incremental_NPV_EUR"
    ] == pytest.approx(
        expected,
        abs=1e-6,
    )


def test_discount_rate_response(economic):

    low = economic.present_value_factor(
        20, 0.04, 0
    )

    high = economic.present_value_factor(
        20, 0.10, 0
    )

    assert high < low


def test_decline_rate_response(economic):

    no_decline = economic.present_value_factor(
        20, 0.07, 0
    )

    decline = economic.present_value_factor(
        20, 0.07, 0.03
    )

    assert decline < no_decline

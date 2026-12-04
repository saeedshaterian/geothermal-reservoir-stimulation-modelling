
import math

import pytest


@pytest.mark.parametrize(
    "radius",
    [0.2, 1.0, 5.0, 20.0],
)
def test_zero_skin(radial, radius):

    result = radial.hawkins_skin(
        0.822,
        0.822,
        radius,
        0.1,
    )

    assert result == pytest.approx(
        0.0,
        abs=1e-12,
    )


@pytest.mark.parametrize(
    "multiplier",
    [0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
)
def test_hawkins_skin_reference(
    radial,
    multiplier,
):

    expected = (
        (1 / multiplier - 1)
        * math.log(1.0 / 0.1)
    )

    actual = radial.hawkins_skin(
        0.822,
        0.822 * multiplier,
        1.0,
        0.1,
    )

    assert actual == pytest.approx(
        expected,
        rel=1e-12,
        abs=1e-12,
    )


def test_damage_skin_positive(radial):

    skin = radial.hawkins_skin(
        0.822,
        0.445,
        1.0,
        0.1,
    )

    assert skin > 0


def test_stimulation_skin_negative(radial):

    skin = radial.hawkins_skin(
        0.822,
        4.110,
        1.0,
        0.1,
    )

    assert skin < 0


def test_zero_thickness_altered_zone(radial):

    skin = radial.hawkins_skin(
        0.822,
        0.1,
        0.1,
        0.1,
    )

    assert skin == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_stimulation_radius_response(radial):

    small = radial.hawkins_skin(
        0.822,
        4.110,
        0.2,
        0.1,
    )

    large = radial.hawkins_skin(
        0.822,
        4.110,
        20.0,
        0.1,
    )

    assert large < small


def test_diminishing_skin_improvement(radial):

    s1 = radial.hawkins_skin(
        0.822, 0.822, 1.0, 0.1
    )

    s2 = radial.hawkins_skin(
        0.822, 1.644, 1.0, 0.1
    )

    s5 = radial.hawkins_skin(
        0.822, 4.110, 1.0, 0.1
    )

    s10 = radial.hawkins_skin(
        0.822, 8.220, 1.0, 0.1
    )

    assert abs(s10 - s5) < abs(s2 - s1)

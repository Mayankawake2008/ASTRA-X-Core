"""Tests for physical and astronomical constants."""

import pytest

from astra_x_core.constants import (
    ASTRONOMICAL_UNIT,
    AVOGADRO_CONSTANT,
    BOLTZMANN_CONSTANT,
    ELEMENTARY_CHARGE,
    GRAVITATIONAL_CONSTANT,
    JULIAN_YEAR,
    LIGHT_YEAR,
    PARSEC,
    PLANCK_CONSTANT,
    SPEED_OF_LIGHT,
    STANDARD_GRAVITY,
    STEFAN_BOLTZMANN_CONSTANT,
)


@pytest.mark.parametrize(
    "actual,expected",
    [
        (SPEED_OF_LIGHT, 299792458.0),
        (PLANCK_CONSTANT, 6.62607015e-34),
        (BOLTZMANN_CONSTANT, 1.380649e-23),
        (AVOGADRO_CONSTANT, 6.02214076e23),
        (ELEMENTARY_CHARGE, 1.602176634e-19),
        (STANDARD_GRAVITY, 9.80665),
        (ASTRONOMICAL_UNIT, 149597870700.0),
        (JULIAN_YEAR, 31557600.0),
    ],
)
def test_defined_constants(actual, expected):
    assert actual == expected


def test_gravitational_constant():
    assert GRAVITATIONAL_CONSTANT == pytest.approx(6.67430e-11, rel=1e-12, abs=0)


def test_stefan_boltzmann_constant():
    assert STEFAN_BOLTZMANN_CONSTANT == pytest.approx(5.670374419e-8, rel=1e-12, abs=0)


def test_light_year_consistency():
    assert LIGHT_YEAR == SPEED_OF_LIGHT * JULIAN_YEAR


def test_parsec_conversion():
    assert PARSEC / LIGHT_YEAR == pytest.approx(3.261563777, rel=1e-9)

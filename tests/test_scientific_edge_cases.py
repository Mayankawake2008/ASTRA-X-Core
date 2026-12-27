"""Regression tests for scientific units, statistics, and error reporting."""

import math
import statistics

import pytest

from astra_x_core.astronomy import (
    absolute_magnitude,
    apparent_magnitude,
    blackbody_surface_flux,
    distance_from_modulus,
    distance_modulus,
    observed_flux,
    parallax_distance,
    peak_wavelength,
    stellar_luminosity,
)
from astra_x_core.statistics import (
    mean,
    mean_absolute_error,
    pearson_correlation,
    percentile,
    standard_deviation,
    summarize,
)
from astra_x_core.units import convert, convert_to_si, supported_units, unit_dimension
from astra_x_core.validation import (
    absolute_error,
    percentage_error,
    relative_error,
    validate_result,
)


@pytest.mark.parametrize("unit", supported_units())
def test_conversion_roundtrip(unit):
    value, si = convert_to_si(2.5, unit)
    assert unit_dimension(si) == unit_dimension(unit)
    assert convert(value, si, unit) == pytest.approx(2.5)


@pytest.mark.parametrize(
    ("value", "source", "target", "expected"),
    [
        (1000, "mg", "g", 1),
        (1, "km2", "m2", 1_000_000),
        (3600, "arcsec", "deg", 1),
        (1, "GHz", "Hz", 1e9),
        (1, "day", "s", 86400),
        (1, "Mpc", "pc", 1e6),
    ],
)
def test_unit_scale(value, source, target, expected):
    assert convert(value, source, target) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("args", "error"),
    [
        ((True, "m", "cm"), TypeError),
        ((float("inf"), "m", "cm"), ValueError),
        ((1, 2, "cm"), TypeError),
        ((1, "unknown", "cm"), ValueError),
        ((1, "kg", "m"), ValueError),
        ((1e308, "km", "m"), OverflowError),
    ],
)
def test_invalid_conversion(args, error):
    with pytest.raises(error):
        convert(*args)


@pytest.mark.parametrize("distance", [0.1, 1, 10, 100, 1000])
def test_magnitude_distance_inverse_relations(distance):
    modulus = distance_modulus(distance)
    assert distance_from_modulus(modulus) == pytest.approx(distance)
    assert apparent_magnitude(
        absolute_magnitude(-4, distance), distance
    ) == pytest.approx(-4)


def test_blackbody_scaling_laws():
    assert stellar_luminosity(2, 5000) / stellar_luminosity(1, 5000) == pytest.approx(4)
    assert blackbody_surface_flux(6000) / blackbody_surface_flux(3000) == pytest.approx(
        16
    )
    assert peak_wavelength(6000) / peak_wavelength(3000) == pytest.approx(0.5)
    assert observed_flux(100, 2) / observed_flux(100, 1) == pytest.approx(0.25)


@pytest.mark.parametrize(
    ("function", "args", "error"),
    [
        (parallax_distance, (True,), TypeError),
        (parallax_distance, (0,), ValueError),
        (distance_modulus, (float("nan"),), ValueError),
        (blackbody_surface_flux, ("5000",), TypeError),
        (stellar_luminosity, (-1, 100), ValueError),
    ],
)
def test_invalid_astronomy(function, args, error):
    with pytest.raises(error):
        function(*args)


def test_descriptive_statistics_on_small_datasets():
    assert standard_deviation([1, 3], sample=False) == 1
    assert percentile([0, 10], 25) == pytest.approx(2.5)
    summary = summarize([7])
    assert summary["sample_variance"] is None
    assert summary["sample_std"] is None
    assert summary["standard_error"] is None
    assert summary["population_variance"] == 0
    assert summarize([1, 3])["range"] == 2
    assert mean(iter([1, 2])) == 1.5
    assert pearson_correlation([1, 2, 3], [3, 2, 1]) == pytest.approx(-1)


@pytest.mark.parametrize(
    ("function", "args", "error"),
    [
        (mean, ([],), ValueError),
        (mean, ([True],), TypeError),
        (mean, ([float("nan")],), ValueError),
        (standard_deviation, ([1],), statistics.StatisticsError),
        (percentile, ([1, 2], True), TypeError),
        (percentile, ([1, 2], 101), ValueError),
        (mean_absolute_error, ([1, 2], [1]), ValueError),
        (pearson_correlation, ([1], [2]), ValueError),
        (pearson_correlation, ([1, 1], [2, 3]), ValueError),
    ],
)
def test_invalid_statistics(function, args, error):
    with pytest.raises(error):
        function(*args)


def test_error_metrics_and_zero_reference():
    assert absolute_error(-4, -5) == 1
    assert relative_error(-4, -5) == pytest.approx(0.2)
    assert percentage_error(-4, -5) == pytest.approx(20)
    assert validate_result(0.01, 0, absolute_tolerance=0.01)["passed"]
    assert validate_result(0.01, 0, absolute_tolerance=0.009)["status"] == "FAIL"
    assert validate_result(0, 0)["relative_error"] is None
    assert validate_result(0, 0)["percentage_error"] is None
    assert validate_result(105, 100, relative_tolerance=0.05)["passed"]


@pytest.mark.parametrize(
    ("function", "args", "kwargs", "error"),
    [
        (absolute_error, (True, 1), {}, TypeError),
        (absolute_error, (float("nan"), 1), {}, ValueError),
        (absolute_error, (1e308, -1e308), {}, OverflowError),
        (relative_error, (1, 0), {}, ValueError),
        (relative_error, (1e308, 1e-308), {}, OverflowError),
        (percentage_error, (1e308, 1), {}, OverflowError),
        (validate_result, (1, 1), {"relative_tolerance": 1}, ValueError),
        (validate_result, (1, 1), {"absolute_tolerance": -1}, ValueError),
    ],
)
def test_invalid_error_metrics(function, args, kwargs, error):
    with pytest.raises(error):
        function(*args, **kwargs)


def test_expected_error_between_known_values():
    result = validate_result(math.pi, 3.14, relative_tolerance=0.001)
    assert result["passed"]
    assert result["allowed_error"] == pytest.approx(0.00314)


@pytest.mark.parametrize(
    ("function", "args"),
    [
        (parallax_distance, (5e-324,)),
        (distance_from_modulus, (-2000,)),
        (peak_wavelength, (5e-324,)),
        (blackbody_surface_flux, (1e-100,)),
        (stellar_luminosity, (1e-200, 5000)),
        (observed_flux, (1, 1e-200)),
    ],
)
def test_astronomy_rejects_nonrepresentable_positive_result(function, args):
    with pytest.raises(OverflowError):
        function(*args)


def test_flux_sequential_division_preserves_representable_result():
    assert observed_flux(1e-300, 1e-200) == pytest.approx(1e100 / (4 * math.pi))

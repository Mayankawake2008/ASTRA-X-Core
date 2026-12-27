"""Analytical benchmarks for ASTRA-X Core."""

import math

from astra_x_core.astronomy import (
    absolute_magnitude,
    apparent_magnitude,
    distance_from_modulus,
    distance_modulus,
    observed_flux,
    parallax_distance,
    peak_wavelength,
    stellar_luminosity,
)
from astra_x_core.constants import (
    ASTRONOMICAL_UNIT,
    LIGHT_YEAR,
    SPEED_OF_LIGHT,
)
from astra_x_core.statistics import (
    mean,
    mean_absolute_error,
    mean_squared_error,
    median,
    pearson_correlation,
    percentile,
    root_mean_squared_error,
    standard_deviation,
    standard_error,
    variance,
)
from astra_x_core.uncertainty import convergence_analysis
from astra_x_core.units import convert

from .numerical import validate_result


def run_benchmarks() -> list[dict]:
    """Execute analytical scientific benchmarks."""

    results = []

    def check(
        name,
        category,
        calculated,
        reference,
        tolerance=1e-9,
        unit="dimensionless",
    ):
        result = validate_result(
            calculated,
            reference,
            relative_tolerance=tolerance,
        )

        results.append(
            {
                "name": name,
                "category": category,
                "unit": unit,
                **result,
            }
        )

    # Physical and astronomical constants

    check(
        "Speed of light",
        "Constants",
        SPEED_OF_LIGHT,
        299792458,
        unit="m/s",
    )

    check(
        "Astronomical unit",
        "Constants",
        ASTRONOMICAL_UNIT,
        149597870700,
        unit="m",
    )

    check(
        "Light year",
        "Constants",
        LIGHT_YEAR,
        9460730472580800,
        unit="m",
    )

    # Scientific unit conversions

    check(
        "Kilometres to metres",
        "Units",
        convert(5, "km", "m"),
        5000,
        unit="m",
    )

    check(
        "Hours to seconds",
        "Units",
        convert(2, "h", "s"),
        7200,
        unit="s",
    )

    check(
        "Degrees to radians",
        "Units",
        convert(180, "deg", "rad"),
        math.pi,
        unit="rad",
    )

    check(
        "Astronomical units to metres",
        "Units",
        convert(1, "AU", "m"),
        149597870700,
        unit="m",
    )

    # Astronomical distance calculations

    check(
        "Stellar parallax distance",
        "Astronomy",
        parallax_distance(0.1),
        10,
        unit="pc",
    )

    check(
        "Distance modulus",
        "Astronomy",
        distance_modulus(100),
        5,
        unit="mag",
    )

    check(
        "Inverse distance modulus",
        "Astronomy",
        distance_from_modulus(5),
        100,
        unit="pc",
    )

    check(
        "Absolute magnitude",
        "Astronomy",
        absolute_magnitude(10, 100),
        5,
        unit="mag",
    )

    check(
        "Apparent magnitude",
        "Astronomy",
        apparent_magnitude(5, 100),
        10,
        unit="mag",
    )

    # Stellar physics

    check(
        "Approximate solar luminosity",
        "Stellar Physics",
        stellar_luminosity(6.957e8, 5772),
        3.828e26,
        tolerance=0.001,
        unit="W",
    )

    check(
        "Solar blackbody peak wavelength",
        "Stellar Physics",
        peak_wavelength(5772),
        502e-9,
        tolerance=0.001,
        unit="m",
    )

    check(
        "Approximate solar irradiance at 1 AU",
        "Stellar Physics",
        observed_flux(3.828e26, 149597870700),
        1361,
        tolerance=0.001,
        unit="W/m2",
    )

    # Descriptive statistics

    data = [1, 2, 3, 4, 5]

    check("Mean", "Statistics", mean(data), 3)

    check("Median", "Statistics", median(data), 3)

    check(
        "Sample variance",
        "Statistics",
        variance(data),
        2.5,
    )

    check(
        "Population variance",
        "Statistics",
        variance(data, sample=False),
        2,
    )

    check(
        "Sample standard deviation",
        "Statistics",
        standard_deviation(data),
        math.sqrt(2.5),
    )

    check(
        "Standard error",
        "Statistics",
        standard_error(data),
        math.sqrt(0.5),
    )

    check(
        "75th percentile",
        "Statistics",
        percentile(data, 75),
        4,
    )

    # Statistical comparison metrics

    actual = [1, 2, 3]
    predicted = [2, 3, 4]

    check(
        "Mean absolute error",
        "Error Metrics",
        mean_absolute_error(actual, predicted),
        1,
    )

    check(
        "Mean squared error",
        "Error Metrics",
        mean_squared_error(actual, predicted),
        1,
    )

    check(
        "Root mean squared error",
        "Error Metrics",
        root_mean_squared_error(actual, predicted),
        1,
    )

    check(
        "Pearson correlation",
        "Error Metrics",
        pearson_correlation([1, 2, 3], [2, 4, 6]),
        1,
    )

    # Statistical convergence

    convergence = convergence_analysis(data, [5])[0]

    check(
        "Convergence mean",
        "Convergence",
        convergence["mean"],
        3,
    )

    check(
        "Convergence sample variance",
        "Convergence",
        convergence["sample_variance"],
        2.5,
    )

    return results


def benchmark_summary() -> dict:
    """Return a summary of analytical benchmark results."""

    results = run_benchmarks()

    total = len(results)
    passed = sum(result["passed"] for result in results)
    failed = total - passed

    categories = {}

    for result in results:
        category = result["category"]

        if category not in categories:
            categories[category] = {
                "total": 0,
                "passed": 0,
                "failed": 0,
            }

        categories[category]["total"] += 1

        if result["passed"]:
            categories[category]["passed"] += 1
        else:
            categories[category]["failed"] += 1

    return {
        "total_benchmarks": total,
        "passed": passed,
        "failed": failed,
        "pass_rate_percent": (passed / total * 100 if total else 0.0),
        "status": "PASS" if failed == 0 else "FAIL",
        "categories": categories,
    }

"""Descriptive statistics for scientific datasets."""

import math
import statistics
from collections.abc import Iterable
from numbers import Real


def _validate_data(data: Iterable[Real]) -> list[float]:
    """Validate a non-empty dataset of finite real numbers."""
    values = []

    for value in data:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError("Dataset must contain real numbers.")

        number = float(value)

        if not math.isfinite(number):
            raise ValueError("Dataset must contain finite values.")

        values.append(number)

    if not values:
        raise ValueError("Dataset must not be empty.")

    return values


def mean(data: Iterable[Real]) -> float:
    """Calculate the arithmetic mean."""
    return statistics.mean(_validate_data(data))


def median(data: Iterable[Real]) -> float:
    """Calculate the median."""
    values = _validate_data(data)
    result = statistics.median(values)
    if math.isfinite(result):
        return result

    # The middle pair can have a representable average even when its sum overflows.
    values.sort()
    middle = len(values) // 2
    return values[middle - 1] / 2 + values[middle] / 2


def variance(
    data: Iterable[Real],
    *,
    sample: bool = True,
) -> float:
    """Calculate sample or population variance."""
    values = _validate_data(data)

    if sample:
        return statistics.variance(values)

    return statistics.pvariance(values)


def standard_deviation(
    data: Iterable[Real],
    *,
    sample: bool = True,
) -> float:
    """Calculate sample or population standard deviation."""
    values = _validate_data(data)

    if sample:
        return statistics.stdev(values)

    return statistics.pstdev(values)


def standard_error(data: Iterable[Real]) -> float:
    """Estimate standard error of the mean for independent samples."""
    values = _validate_data(data)

    return statistics.stdev(values) / math.sqrt(len(values))


def percentile(
    data: Iterable[Real],
    q: float,
) -> float:
    """Calculate a percentile using linear interpolation."""
    values = sorted(_validate_data(data))

    if isinstance(q, bool) or not isinstance(q, Real):
        raise TypeError("Percentile must be a real number.")

    if not math.isfinite(q) or not 0 <= q <= 100:
        raise ValueError("Percentile must be between 0 and 100.")

    position = (len(values) - 1) * q / 100
    lower = math.floor(position)
    upper = math.ceil(position)

    if lower == upper:
        return values[lower]

    fraction = position - lower

    return values[lower] * (1 - fraction) + values[upper] * fraction


def summarize(data: Iterable[Real]) -> dict:
    """Return descriptive statistics for a dataset."""
    values = _validate_data(data)
    count = len(values)
    value_range = max(values) - min(values)
    if not math.isfinite(value_range):
        raise OverflowError("Non-finite data range.")
    return {
        "count": count,
        "minimum": min(values),
        "maximum": max(values),
        "mean": statistics.mean(values),
        "median": median(values),
        "range": value_range,
        "population_variance": statistics.pvariance(values),
        "population_std": statistics.pstdev(values),
        "sample_variance": (statistics.variance(values) if count > 1 else None),
        "sample_std": (statistics.stdev(values) if count > 1 else None),
        "standard_error": (standard_error(values) if count > 1 else None),
        "q1": percentile(values, 25),
        "q3": percentile(values, 75),
    }

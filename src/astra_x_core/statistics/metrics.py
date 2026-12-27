"""Statistical comparison and error metrics."""

import math
import statistics
from collections.abc import Iterable
from numbers import Real

from .descriptive import _validate_data


def _paired_data(
    actual: Iterable[Real],
    predicted: Iterable[Real],
) -> tuple[list[float], list[float]]:
    """Validate two equally sized numerical datasets."""
    x = _validate_data(actual)
    y = _validate_data(predicted)

    if len(x) != len(y):
        raise ValueError("Datasets must have equal lengths.")

    return x, y


def mean_absolute_error(
    actual: Iterable[Real],
    predicted: Iterable[Real],
) -> float:
    """Calculate mean absolute error."""
    x, y = _paired_data(actual, predicted)

    return statistics.mean(abs(a - b) for a, b in zip(x, y, strict=True))


def mean_squared_error(
    actual: Iterable[Real],
    predicted: Iterable[Real],
) -> float:
    """Calculate mean squared error."""
    x, y = _paired_data(actual, predicted)

    return statistics.mean((a - b) ** 2 for a, b in zip(x, y, strict=True))


def root_mean_squared_error(
    actual: Iterable[Real],
    predicted: Iterable[Real],
) -> float:
    """Calculate root mean squared error."""
    return math.sqrt(mean_squared_error(actual, predicted))


def pearson_correlation(
    x: Iterable[Real],
    y: Iterable[Real],
) -> float:
    """Calculate Pearson's correlation coefficient."""
    a, b = _paired_data(x, y)

    if len(a) < 2:
        raise ValueError("At least two observations are required.")

    if min(a) == max(a) or min(b) == max(b):
        raise ValueError("Correlation is undefined for constant datasets.")

    return statistics.correlation(a, b)

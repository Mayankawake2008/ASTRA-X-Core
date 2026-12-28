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


def _absolute_residuals(
    actual: Iterable[Real], predicted: Iterable[Real]
) -> list[float]:
    x, y = _paired_data(actual, predicted)
    residuals = [abs(a - b) for a, b in zip(x, y, strict=True)]
    if not all(math.isfinite(value) for value in residuals):
        raise OverflowError("Non-finite residual.")
    return residuals


def mean_absolute_error(
    actual: Iterable[Real],
    predicted: Iterable[Real],
) -> float:
    """Calculate mean absolute error."""
    return statistics.mean(_absolute_residuals(actual, predicted))


def mean_squared_error(
    actual: Iterable[Real],
    predicted: Iterable[Real],
) -> float:
    """Calculate mean squared error."""
    return statistics.mean(value**2 for value in _absolute_residuals(actual, predicted))


def root_mean_squared_error(
    actual: Iterable[Real],
    predicted: Iterable[Real],
) -> float:
    """Calculate root mean squared error."""
    residuals = _absolute_residuals(actual, predicted)
    scale = max(residuals)
    if scale == 0:
        return 0.0
    # Scale the residuals before squaring to avoid unnecessary overflow and underflow.
    normalized = math.fsum((value / scale) ** 2 for value in residuals)
    return scale * math.sqrt(normalized / len(residuals))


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

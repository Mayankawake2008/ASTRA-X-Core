"""Statistical outlier detection for scientific datasets."""

import math
from collections.abc import Iterable
from numbers import Real

from astra_x_core.statistics import (
    mean,
    percentile,
    standard_deviation,
)


def _validate_data(data: Iterable[Real]) -> list[float]:
    """Validate a finite numerical dataset."""

    values = []

    for value in data:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError("Dataset must contain real numbers.")

        number = float(value)

        if not math.isfinite(number):
            raise ValueError("Dataset must contain finite values.")

        values.append(number)

    if len(values) < 2:
        raise ValueError("At least two observations are required.")

    return values


def _validate_threshold(value: Real) -> float:
    """Validate a positive finite threshold."""

    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError("Threshold must be a real number.")

    value = float(value)

    if not math.isfinite(value) or value <= 0:
        raise ValueError("Threshold must be finite and positive.")

    return value


def detect_iqr_outliers(
    data: Iterable[Real],
    *,
    multiplier: float = 1.5,
) -> dict:
    """Identify potential outliers using the IQR method."""

    values = _validate_data(data)
    multiplier = _validate_threshold(multiplier)

    q1 = percentile(values, 25)
    q3 = percentile(values, 75)

    iqr = q3 - q1

    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr
    if not all(math.isfinite(value) for value in (iqr, lower, upper)):
        raise OverflowError("Non-finite IQR or outlier bounds.")

    indices = [
        index for index, value in enumerate(values) if value < lower or value > upper
    ]

    return {
        "method": "Interquartile range",
        "sample_count": len(values),
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "multiplier": multiplier,
        "lower_bound": lower,
        "upper_bound": upper,
        "outlier_count": len(indices),
        "outlier_indices": indices,
        "outlier_values": [values[i] for i in indices],
    }


def detect_zscore_outliers(
    data: Iterable[Real],
    *,
    threshold: float = 3.0,
) -> dict:
    """Identify potential outliers using absolute Z-scores."""

    values = _validate_data(data)
    threshold = _validate_threshold(threshold)

    average = mean(values)
    std = standard_deviation(values, sample=False)

    if std == 0:
        zscores = [0.0] * len(values)
    else:
        zscores = [(value - average) / std for value in values]

    if not all(math.isfinite(score) for score in zscores):
        raise OverflowError("Non-finite Z-score.")
    indices = [index for index, score in enumerate(zscores) if abs(score) > threshold]

    return {
        "method": "Z-score",
        "sample_count": len(values),
        "mean": average,
        "population_standard_deviation": std,
        "threshold": threshold,
        "zscores": zscores,
        "outlier_count": len(indices),
        "outlier_indices": indices,
        "outlier_values": [values[i] for i in indices],
    }

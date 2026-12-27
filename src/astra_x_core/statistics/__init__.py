"""Public scientific statistics API."""

from .descriptive import (
    mean,
    median,
    percentile,
    standard_deviation,
    standard_error,
    summarize,
    variance,
)
from .metrics import (
    mean_absolute_error,
    mean_squared_error,
    pearson_correlation,
    root_mean_squared_error,
)

__all__ = [
    "mean",
    "mean_absolute_error",
    "mean_squared_error",
    "median",
    "pearson_correlation",
    "percentile",
    "root_mean_squared_error",
    "standard_deviation",
    "standard_error",
    "summarize",
    "variance",
]

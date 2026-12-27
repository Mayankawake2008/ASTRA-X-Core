"""Scientific numerical dataset quality assessment."""

import math
from collections.abc import Iterable
from numbers import Real

from astra_x_core.statistics import summarize


def assess_data_quality(
    data: Iterable,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
) -> dict:
    """Assess the structural quality of numerical data."""

    for name, bound in (
        ("Minimum", minimum),
        ("Maximum", maximum),
    ):
        if bound is not None:
            if isinstance(bound, bool) or not isinstance(bound, Real):
                raise TypeError(f"{name} must be a real number.")

            if not math.isfinite(bound):
                raise ValueError(f"{name} must be finite.")

    if minimum is not None and maximum is not None:
        if minimum > maximum:
            raise ValueError("Minimum cannot exceed maximum.")

    values = list(data)

    if not values:
        raise ValueError("Dataset must not be empty.")

    missing_indices = []
    invalid_indices = []
    nonfinite_indices = []
    out_of_range_indices = []
    duplicate_indices = []

    valid_values = []
    seen = set()

    for index, value in enumerate(values):
        if value is None:
            missing_indices.append(index)
            continue

        if isinstance(value, bool) or not isinstance(value, Real):
            invalid_indices.append(index)
            continue

        number = float(value)

        if not math.isfinite(number):
            nonfinite_indices.append(index)
            continue

        if number in seen:
            duplicate_indices.append(index)

        seen.add(number)

        if (minimum is not None and number < minimum) or (
            maximum is not None and number > maximum
        ):
            out_of_range_indices.append(index)
            continue

        valid_values.append(number)

    total = len(values)
    valid_count = len(valid_values)

    return {
        "total_count": total,
        "valid_count": valid_count,
        "missing_count": len(missing_indices),
        "invalid_count": len(invalid_indices),
        "nonfinite_count": len(nonfinite_indices),
        "out_of_range_count": len(out_of_range_indices),
        "duplicate_count": len(duplicate_indices),
        "missing_indices": missing_indices,
        "invalid_indices": invalid_indices,
        "nonfinite_indices": nonfinite_indices,
        "out_of_range_indices": out_of_range_indices,
        "duplicate_indices": duplicate_indices,
        "completeness_percent": ((total - len(missing_indices)) / total * 100),
        "valid_data_percent": valid_count / total * 100,
        "all_values_valid": valid_count == total,
        "statistics": (summarize(valid_values) if valid_values else None),
    }

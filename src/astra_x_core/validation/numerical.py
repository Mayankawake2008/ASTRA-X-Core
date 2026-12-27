"""Numerical validation for scientific calculations."""

import math
from numbers import Real


def _finite_number(value: Real, name: str) -> float:
    """Validate a finite real number."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a real number.")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite.")

    return value


def absolute_error(calculated: Real, reference: Real) -> float:
    """Calculate absolute numerical error."""
    calculated = _finite_number(calculated, "Calculated value")
    reference = _finite_number(reference, "Reference value")

    error = abs(calculated - reference)

    if not math.isfinite(error):
        raise OverflowError("Non-finite absolute error.")

    return error


def relative_error(calculated: Real, reference: Real) -> float:
    """Calculate absolute relative error."""
    reference = _finite_number(reference, "Reference value")

    if reference == 0:
        raise ValueError("Relative error is undefined for a zero reference.")

    error = absolute_error(calculated, reference) / abs(reference)

    if not math.isfinite(error):
        raise OverflowError("Non-finite relative error.")

    return error


def percentage_error(calculated: Real, reference: Real) -> float:
    """Calculate absolute percentage error."""
    error = relative_error(calculated, reference) * 100

    if not math.isfinite(error):
        raise OverflowError("Non-finite percentage error.")

    return error


def validate_result(
    calculated: Real,
    reference: Real,
    *,
    relative_tolerance: float = 1e-6,
    absolute_tolerance: float = 0.0,
) -> dict:
    """Compare a calculated result against a reference value."""

    calculated = _finite_number(calculated, "Calculated value")
    reference = _finite_number(reference, "Reference value")

    relative_tolerance = _finite_number(relative_tolerance, "Relative tolerance")

    absolute_tolerance = _finite_number(absolute_tolerance, "Absolute tolerance")

    if not 0 <= relative_tolerance < 1:
        raise ValueError("Relative tolerance must be in [0, 1).")

    if absolute_tolerance < 0:
        raise ValueError("Absolute tolerance cannot be negative.")

    abs_error = absolute_error(calculated, reference)

    rel_error = relative_error(calculated, reference) if reference != 0 else None

    percent_error = percentage_error(calculated, reference) if reference != 0 else None

    allowed_error = max(
        absolute_tolerance,
        relative_tolerance * abs(reference),
    )

    passed = abs_error <= allowed_error

    return {
        "calculated": calculated,
        "reference": reference,
        "absolute_error": abs_error,
        "relative_error": rel_error,
        "percentage_error": percent_error,
        "relative_tolerance": relative_tolerance,
        "absolute_tolerance": absolute_tolerance,
        "allowed_error": allowed_error,
        "passed": passed,
        "status": "PASS" if passed else "FAIL",
    }

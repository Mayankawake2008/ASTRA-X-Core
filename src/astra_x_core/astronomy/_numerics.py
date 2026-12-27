"""Shared output checks for positive astronomical quantities."""

import math


def require_positive_result(value: float) -> float:
    """Reject overflow or underflow of a strictly positive result."""
    if not math.isfinite(value) or value <= 0:
        raise OverflowError("Calculation exceeded the supported floating-point range.")
    return value

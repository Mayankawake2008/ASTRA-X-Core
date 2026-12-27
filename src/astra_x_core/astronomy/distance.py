"""Educational astronomical distance calculations."""

import math

from ._numerics import require_positive_result


def _finite(value: float, name: str) -> float:
    """Validate a finite real numerical value."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number.")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite.")

    return value


def _positive(value: float, name: str) -> float:
    """Validate a positive finite numerical value."""
    value = _finite(value, name)

    if value <= 0:
        raise ValueError(f"{name} must be positive.")

    return value


def parallax_distance(parallax_arcsec: float) -> float:
    """Calculate distance in parsecs from parallax."""
    parallax = _positive(parallax_arcsec, "Parallax")

    return require_positive_result(1.0 / parallax)


def distance_modulus(distance_pc: float) -> float:
    """Calculate distance modulus without extinction."""
    distance = _positive(distance_pc, "Distance")

    return 5 * math.log10(distance) - 5


def absolute_magnitude(
    apparent_magnitude: float,
    distance_pc: float,
) -> float:
    """Calculate absolute magnitude without extinction."""
    magnitude = _finite(apparent_magnitude, "Magnitude")

    return magnitude - distance_modulus(distance_pc)


def apparent_magnitude(
    absolute_mag: float,
    distance_pc: float,
) -> float:
    """Calculate apparent magnitude without extinction."""
    magnitude = _finite(absolute_mag, "Magnitude")

    return magnitude + distance_modulus(distance_pc)


def distance_from_modulus(modulus: float) -> float:
    """Calculate distance in parsecs from distance modulus."""
    modulus = _finite(modulus, "Distance modulus")

    return require_positive_result(10 ** ((modulus + 5) / 5))

"""Scientific and astronomical unit conversions."""

import math
from numbers import Real

from astra_x_core.constants import (
    ASTRONOMICAL_UNIT,
    LIGHT_YEAR,
    PARSEC,
)

# Unit: (physical dimension, SI conversion factor)
_UNITS = {
    "dimensionless": ("dimensionless", 1.0),
    # Length
    "mm": ("length", 0.001),
    "cm": ("length", 0.01),
    "m": ("length", 1.0),
    "km": ("length", 1000.0),
    "AU": ("length", ASTRONOMICAL_UNIT),
    "ly": ("length", LIGHT_YEAR),
    "pc": ("length", PARSEC),
    "kpc": ("length", PARSEC * 1000),
    "Mpc": ("length", PARSEC * 1_000_000),
    # Mass
    "mg": ("mass", 0.000001),
    "g": ("mass", 0.001),
    "kg": ("mass", 1.0),
    # Time
    "ms": ("time", 0.001),
    "s": ("time", 1.0),
    "min": ("time", 60.0),
    "h": ("time", 3600.0),
    "day": ("time", 86400.0),
    "yr": ("time", 31557600.0),
    # Area
    "cm2": ("area", 0.0001),
    "m2": ("area", 1.0),
    "km2": ("area", 1_000_000.0),
    # Angle
    "rad": ("angle", 1.0),
    "deg": ("angle", math.pi / 180),
    "arcmin": ("angle", math.pi / 10800),
    "arcsec": ("angle", math.pi / 648000),
    # Frequency
    "Hz": ("frequency", 1.0),
    "kHz": ("frequency", 1000.0),
    "MHz": ("frequency", 1_000_000.0),
    "GHz": ("frequency", 1_000_000_000.0),
}

_SI_UNITS = {
    "dimensionless": "dimensionless",
    "length": "m",
    "mass": "kg",
    "time": "s",
    "area": "m2",
    "angle": "rad",
    "frequency": "Hz",
}


def _validate_value(value: Real) -> float:
    """Validate a finite real numerical value."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError("Value must be a real number.")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError("Value must be finite.")

    return value


def _get_unit(unit: str) -> tuple[str, float]:
    """Return dimension and conversion factor."""
    if not isinstance(unit, str):
        raise TypeError("Unit must be a string.")

    if unit not in _UNITS:
        raise ValueError(f"Unsupported unit: {unit}")

    return _UNITS[unit]


def convert(
    value: Real,
    from_unit: str,
    to_unit: str,
) -> float:
    """Convert between dimensionally compatible units."""
    value = _validate_value(value)

    from_dimension, from_factor = _get_unit(from_unit)
    to_dimension, to_factor = _get_unit(to_unit)

    if from_dimension != to_dimension:
        raise ValueError(f"Incompatible units: {from_unit} and {to_unit}")

    result = value * (from_factor / to_factor)

    if not math.isfinite(result):
        raise OverflowError("Conversion produced a non-finite result.")

    return result


def convert_to_si(
    value: Real,
    unit: str,
) -> tuple[float, str]:
    """Convert a numerical value to its SI unit."""
    dimension, _ = _get_unit(unit)
    si_unit = _SI_UNITS[dimension]

    return convert(value, unit, si_unit), si_unit


def supported_units() -> tuple[str, ...]:
    """Return all supported unit symbols."""
    return tuple(sorted(_UNITS))


def unit_dimension(unit: str) -> str:
    """Return the physical dimension of a unit."""
    dimension, _ = _get_unit(unit)
    return dimension

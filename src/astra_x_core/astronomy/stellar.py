"""Educational stellar physics calculations."""

import math

from astra_x_core.constants import STEFAN_BOLTZMANN_CONSTANT

from ._numerics import require_positive_result

WIEN_DISPLACEMENT_CONSTANT = 2.897771955e-3


def _positive(value: float, name: str) -> float:
    """Validate a positive finite numerical value."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number.")

    value = float(value)

    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be positive and finite.")

    return value


def stellar_luminosity(
    radius_m: float,
    temperature_k: float,
) -> float:
    """Calculate ideal blackbody luminosity in watts."""
    radius = _positive(radius_m, "Radius")
    temperature = _positive(temperature_k, "Temperature")

    return require_positive_result(
        4 * math.pi * radius**2 * STEFAN_BOLTZMANN_CONSTANT * temperature**4
    )


def observed_flux(
    luminosity_w: float,
    distance_m: float,
) -> float:
    """Calculate isotropic observed flux in W/m^2."""
    luminosity = _positive(luminosity_w, "Luminosity")
    distance = _positive(distance_m, "Distance")

    # Sequential division avoids squaring an extremely small or large distance.
    return require_positive_result((luminosity / distance) / (4 * math.pi) / distance)


def peak_wavelength(temperature_k: float) -> float:
    """Calculate the peak of the per-wavelength blackbody spectrum in metres."""
    temperature = _positive(temperature_k, "Temperature")

    return require_positive_result(WIEN_DISPLACEMENT_CONSTANT / temperature)


def blackbody_surface_flux(temperature_k: float) -> float:
    """Calculate ideal blackbody surface flux in W/m^2."""
    temperature = _positive(temperature_k, "Temperature")

    return require_positive_result(STEFAN_BOLTZMANN_CONSTANT * temperature**4)

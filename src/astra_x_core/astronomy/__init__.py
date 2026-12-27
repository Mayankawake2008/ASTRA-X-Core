"""Public educational astronomy API."""

from .distance import (
    absolute_magnitude,
    apparent_magnitude,
    distance_from_modulus,
    distance_modulus,
    parallax_distance,
)
from .stellar import (
    blackbody_surface_flux,
    observed_flux,
    peak_wavelength,
    stellar_luminosity,
)

__all__ = [
    "absolute_magnitude",
    "apparent_magnitude",
    "blackbody_surface_flux",
    "distance_from_modulus",
    "distance_modulus",
    "observed_flux",
    "parallax_distance",
    "peak_wavelength",
    "stellar_luminosity",
]

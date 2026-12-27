"""Astronomical constants and conventional distance units."""

from typing import Final

# Astronomical unit (m)
ASTRONOMICAL_UNIT: Final[float] = 149_597_870_700.0

# Julian year (s)
JULIAN_YEAR: Final[float] = 31_557_600.0

# Light-year based on the Julian year (m)
LIGHT_YEAR: Final[float] = 9_460_730_472_580_800.0

# Parsec (m), rounded
PARSEC: Final[float] = 3.085677581491367e16

# IAU nominal solar radius (m)
SOLAR_RADIUS: Final[float] = 6.957e8

# IAU nominal solar luminosity (W)
SOLAR_LUMINOSITY: Final[float] = 3.828e26

# Approximate mean Earth radius (m)
EARTH_MEAN_RADIUS: Final[float] = 6_371_000.0

# Approximate mean lunar radius (m)
MOON_MEAN_RADIUS: Final[float] = 1_737_400.0

# Approximate mean Mars radius (m)
MARS_MEAN_RADIUS: Final[float] = 3_389_500.0

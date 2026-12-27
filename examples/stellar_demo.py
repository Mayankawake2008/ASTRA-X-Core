"""Educational stellar distance, radiation and uncertainty calculations."""

from astra_x_core.astronomy import observed_flux, parallax_distance, peak_wavelength
from astra_x_core.constants import ASTRONOMICAL_UNIT, SOLAR_LUMINOSITY
from astra_x_core.uncertainty import parallax_distance_uncertainty


def main() -> None:
    print(f"Parallax distance: {parallax_distance(0.1):.2f} pc")
    print(f"Solar blackbody peak: {peak_wavelength(5772) * 1e9:.2f} nm")
    flux = observed_flux(SOLAR_LUMINOSITY, ASTRONOMICAL_UNIT)
    print(f"Nominal solar irradiance at 1 AU: {flux:.2f} W/m^2")
    result = parallax_distance_uncertainty(0.1, 0.001, 10000, seed=42)
    print(
        f"Empirical simulated interval: {result['lower_distance_pc']:.3f}"
        f" to {result['upper_distance_pc']:.3f} pc"
    )
    print("Educational estimate; not a calibrated confidence interval.")


if __name__ == "__main__":
    main()

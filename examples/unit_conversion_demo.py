"""Educational physical and astronomical unit conversions."""

from astra_x_core.units import convert, convert_to_si, supported_units


def main() -> None:
    print("ASTRA-X Core - Unit Conversion Demo")
    print("----------------------------------")

    distance = convert(5, "km", "m")
    print(f"5 kilometres = {distance:.0f} metres")

    seconds, unit = convert_to_si(2, "h")
    print(f"2 hours = {seconds:.0f} {unit}")

    au_km = convert(1, "AU", "km")
    print(f"1 astronomical unit = {au_km:,.1f} km")

    year_seconds = convert(1, "yr", "s")
    print(f"1 Julian year = {year_seconds:,.0f} seconds")

    print("\nSupported units:")
    print(supported_units())

    print("\nUnit symbols are case-sensitive.")
    print("The year unit represents a Julian year of 365.25 days.")


if __name__ == "__main__":
    main()

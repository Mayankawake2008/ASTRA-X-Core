"""Educational numerical verification and analytical benchmarks."""

from astra_x_core.validation import benchmark_summary, validate_result


def main() -> None:
    print("ASTRA-X Core - Analytical Validation Demo")
    print("-----------------------------------------")

    reference = 10.0
    tolerance = 0.002

    print("\nNumerical comparison:")
    print(f"Reference value: {reference}")
    print(f"Relative tolerance: {tolerance * 100:.2f}%")

    for calculated in (10.01, 10.05):
        result = validate_result(
            calculated,
            reference,
            relative_tolerance=tolerance,
        )

        print(f"\nCalculated value: {calculated}")
        print(f"Passed: {result['passed']}")

    print("\nBuilt-in analytical benchmark summary:")

    summary = benchmark_summary()

    for name, value in summary.items():
        print(f"{name}: {value}")

    print("\nScientific limitations:")
    print("Benchmark agreement depends on reference values and tolerances.")
    print("Analytical consistency is not independent scientific validation.")
    print("Passing benchmarks does not establish operational suitability.")


if __name__ == "__main__":
    main()

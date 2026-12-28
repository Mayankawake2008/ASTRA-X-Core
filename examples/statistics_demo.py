"""Educational statistical analysis of synthetic observations."""

from astra_x_core.statistics import mean_absolute_error, summarize


def main() -> None:
    print("ASTRA-X Core - Statistics Demo")
    print("------------------------------")

    observations = [9.8, 9.9, 10.0, 10.1, 10.2]

    print(f"Synthetic observations: {observations}")

    summary = summarize(observations)

    print("\nDescriptive statistics:")
    for name, value in summary.items():
        print(f"{name}: {value}")

    reference = [10.0] * len(observations)
    mae = mean_absolute_error(observations, reference)

    print(f"\nMean absolute error: {mae:.4f}")

    print("\nScientific limitations:")
    print("These observations are synthetic educational data.")
    print("Descriptive statistics do not establish model validity.")
    print("Mean absolute error does not identify systematic bias.")


if __name__ == "__main__":
    main()

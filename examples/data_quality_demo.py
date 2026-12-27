"""Explore documented synthetic observations without external data."""

from astra_x_core.data_quality import assess_data_quality, detect_iqr_outliers
from astra_x_core.datasets import load_dataset


def main() -> None:
    dataset = load_dataset("outlier_example")
    print(dataset["title"])
    print(f"Synthetic: {dataset['synthetic']}")
    values = dataset["values"]
    quality = assess_data_quality(values)
    print(f"Valid observations: {quality['valid_count']}")
    outliers = detect_iqr_outliers(values)
    print(f"Potential outlier indices: {outliers['outlier_indices']}")
    print("Outlier flags are not proof of measurement error.")


if __name__ == "__main__":
    main()

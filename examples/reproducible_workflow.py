"""Run a reproducible educational photometry workflow without external data."""

import csv
import json
import platform
from pathlib import Path
from tempfile import TemporaryDirectory

from astra_x_core import __version__
from astra_x_core.data_quality import assess_data_quality, detect_iqr_outliers
from astra_x_core.datasets import export_dataset_csv, generate_photometric_dataset
from astra_x_core.uncertainty import convergence_analysis


def main() -> None:
    dataset = generate_photometric_dataset(10.0, 0.02, 100, seed=42)
    values = dataset["values"]
    quality = assess_data_quality(values)
    flags = detect_iqr_outliers(values)
    checkpoints = convergence_analysis(values, [10, 50, 100])

    # Write to a temporary directory so repeated runs never overwrite user files.
    with TemporaryDirectory(prefix="astra-photometry-") as directory:
        path = Path(directory) / "photometry.csv"
        export_dataset_csv(dataset, path)
        with path.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        if [float(row["value"]) for row in rows] != values:
            raise RuntimeError("CSV round-trip did not preserve observations.")

    report = {
        "package_version": __version__,
        "python_version": platform.python_version(),
        "synthetic": True,
        "seed": dataset["seed"],
        "nominal_magnitude": dataset["nominal_magnitude"],
        "measurement_uncertainty_mag": dataset["measurement_uncertainty"],
        "valid_count": quality["valid_count"],
        "sample_count": dataset["sample_count"],
        "mean_magnitude": quality["statistics"]["mean"],
        "iqr_flagged_indices": flags["outlier_indices"],
        "convergence": checkpoints,
        "csv_roundtrip_rows": len(rows),
        "limitations": (
            "Synthetic independent Gaussian noise; flags and convergence are "
            "descriptive, not evidence of real telescope performance."
        ),
    }
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

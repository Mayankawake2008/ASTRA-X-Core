"""CSV export for numerical scientific datasets."""

import csv
import math
from collections.abc import Mapping
from numbers import Real
from pathlib import Path


def export_dataset_csv(
    dataset: Mapping,
    path: str | Path,
) -> None:
    """Export validated numerical observations to CSV.

    Existing files are not overwritten.
    """

    if not isinstance(dataset, Mapping):
        raise TypeError("Dataset must be a mapping.")

    values = dataset.get("values")
    unit = dataset.get("unit")

    if not isinstance(values, (list, tuple)):
        raise ValueError("Dataset must contain numerical values.")

    if not values:
        raise ValueError("Dataset must not be empty.")

    if not isinstance(unit, str) or not unit.strip():
        raise ValueError("Dataset must specify a unit.")

    # Prevent spreadsheet formula interpretation.
    if unit.lstrip().startswith(("=", "+", "-", "@")):
        raise ValueError("Invalid unit label.")

    numbers = []

    for value in values:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError("Dataset values must be real numbers.")

        number = float(value)

        if not math.isfinite(number):
            raise ValueError("Dataset values must be finite.")

        numbers.append(number)

    with Path(path).open(
        "x",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.writer(file)

        writer.writerow(["index", "value", "unit"])

        for index, value in enumerate(numbers):
            writer.writerow([index, value, unit])

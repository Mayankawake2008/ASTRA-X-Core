"""Educational scientific datasets and synthetic observations."""

from .catalogue import (
    dataset_metadata,
    list_datasets,
    load_dataset,
)
from .export import export_dataset_csv
from .synthetic import generate_photometric_dataset

__all__ = [
    "dataset_metadata",
    "export_dataset_csv",
    "generate_photometric_dataset",
    "list_datasets",
    "load_dataset",
]

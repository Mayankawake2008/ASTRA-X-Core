"""Built-in educational scientific datasets."""

from copy import deepcopy

_DATASETS = {
    "stellar_parallax": {
        "title": "Synthetic stellar parallax observations",
        "description": (
            "Illustrative stellar parallax measurements "
            "for educational distance calculations."
        ),
        "unit": "arcsec",
        "source": "ASTRA-X Core educational example",
        "synthetic": True,
        "values": [
            0.100,
            0.105,
            0.098,
            0.102,
            0.097,
            0.101,
            0.103,
            0.099,
            0.104,
            0.096,
        ],
    },
    "stellar_temperature": {
        "title": "Illustrative stellar temperatures",
        "description": (
            "Example temperatures for educational blackbody radiation calculations."
        ),
        "unit": "K",
        "source": "ASTRA-X Core educational example",
        "synthetic": True,
        "values": [
            3000,
            3500,
            4000,
            4500,
            5000,
            5500,
            6000,
            7500,
            10000,
            15000,
        ],
    },
    "photometric_magnitude": {
        "title": "Synthetic photometric observations",
        "description": ("Illustrative apparent magnitude measurements."),
        "unit": "mag",
        "source": "ASTRA-X Core educational example",
        "synthetic": True,
        "values": [
            10.01,
            10.03,
            9.98,
            10.02,
            9.99,
            10.00,
            10.04,
            9.97,
            10.01,
            10.02,
        ],
    },
    "outlier_example": {
        "title": "Statistical outlier example",
        "description": (
            "Synthetic observations containing one deliberately unusual value."
        ),
        "unit": "dimensionless",
        "source": "ASTRA-X Core educational example",
        "synthetic": True,
        "values": [10, 11, 12, 13, 14, 15, 16, 100],
    },
    "descriptive_statistics": {
        "title": "Descriptive statistics benchmark",
        "description": (
            "Simple numerical dataset with known analytical statistical properties."
        ),
        "unit": "dimensionless",
        "source": "ASTRA-X Core analytical example",
        "synthetic": True,
        "values": [1, 2, 3, 4, 5],
    },
}


def list_datasets() -> tuple[str, ...]:
    """Return available built-in dataset identifiers."""

    return tuple(sorted(_DATASETS))


def load_dataset(dataset_id: str) -> dict:
    """Return an independent copy of a built-in dataset."""

    if not isinstance(dataset_id, str):
        raise TypeError("Dataset identifier must be a string.")

    if dataset_id not in _DATASETS:
        raise KeyError(f"Unknown dataset: {dataset_id}")

    dataset = deepcopy(_DATASETS[dataset_id])

    return {
        "dataset_id": dataset_id,
        "sample_count": len(dataset["values"]),
        **dataset,
    }


def dataset_metadata(dataset_id: str) -> dict:
    """Return dataset metadata without numerical observations."""

    dataset = load_dataset(dataset_id)
    del dataset["values"]

    return dataset

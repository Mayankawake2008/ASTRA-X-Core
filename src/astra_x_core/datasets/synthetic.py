"""Reproducible synthetic astronomical observations."""

from astra_x_core.uncertainty import normal_samples


def generate_photometric_dataset(
    magnitude: float = 10.0,
    uncertainty: float = 0.02,
    count: int = 100,
    *,
    seed: int | None = None,
) -> dict:
    """Generate synthetic photometric magnitude observations.

    Assumes independent Gaussian measurement noise.
    Does not represent actual telescope observations.
    """

    values = normal_samples(
        magnitude,
        uncertainty,
        count,
        seed=seed,
    )

    return {
        "dataset_id": "synthetic_photometry",
        "title": "Synthetic photometric observations",
        "description": (
            "Simulated magnitude measurements with Gaussian measurement noise."
        ),
        "unit": "mag",
        "source": "ASTRA-X Core synthetic generator",
        "synthetic": True,
        "sample_count": count,
        "nominal_magnitude": float(magnitude),
        "measurement_uncertainty": float(uncertainty),
        "seed": seed,
        "values": values,
    }

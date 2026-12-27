"""Monte Carlo uncertainty analysis for astronomical observations."""

import math

from astra_x_core.astronomy import parallax_distance
from astra_x_core.statistics import percentile, summarize

from .sampling import normal_samples


def parallax_distance_uncertainty(
    parallax_arcsec: float,
    uncertainty_arcsec: float,
    count: int = 10_000,
    *,
    seed: int | None = None,
    interval: float = 95.0,
) -> dict:
    """Estimate stellar distance uncertainty using Monte Carlo sampling.

    Assumes independent normally distributed parallax measurements
    with relatively small fractional uncertainty. The returned interval is
    an empirical central interval of transformed samples, not a calibrated
    confidence interval or Bayesian credible interval for the true distance.
    At least two samples are required for the sample standard deviation.
    """

    if isinstance(parallax_arcsec, bool):
        raise TypeError("Parallax must be a real number.")

    if isinstance(uncertainty_arcsec, bool):
        raise TypeError("Uncertainty must be a real number.")

    if not math.isfinite(parallax_arcsec) or parallax_arcsec <= 0:
        raise ValueError("Parallax must be finite and positive.")

    if not math.isfinite(uncertainty_arcsec) or uncertainty_arcsec <= 0:
        raise ValueError("Uncertainty must be finite and positive.")

    if uncertainty_arcsec / parallax_arcsec > 0.1:
        raise ValueError(
            "This educational estimator requires fractional "
            "parallax uncertainty of 10% or less."
        )

    if isinstance(interval, bool):
        raise TypeError("Interval must be a real number.")

    if not math.isfinite(interval) or not 0 < interval < 100:
        raise ValueError("Interval must be between 0 and 100.")

    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("Sample count must be an integer.")
    if count < 2:
        raise ValueError("Distance uncertainty requires at least two samples.")

    parallaxes = normal_samples(
        parallax_arcsec,
        uncertainty_arcsec,
        count,
        seed=seed,
    )

    if any(value <= 0 for value in parallaxes):
        raise ValueError("Non-positive parallax sample encountered.")

    distances = [parallax_distance(value) for value in parallaxes]

    summary = summarize(distances)

    tail = (100.0 - interval) / 2.0

    return {
        "method": "Monte Carlo parallax uncertainty",
        "sample_count": count,
        "seed": seed,
        "parallax_arcsec": parallax_arcsec,
        "uncertainty_arcsec": uncertainty_arcsec,
        "nominal_distance_pc": parallax_distance(parallax_arcsec),
        "mean_distance_pc": summary["mean"],
        "median_distance_pc": summary["median"],
        "standard_deviation_pc": summary["sample_std"],
        "interval_percent": interval,
        "lower_distance_pc": percentile(distances, tail),
        "upper_distance_pc": percentile(distances, 100.0 - tail),
        "distance_summary": summary,
    }

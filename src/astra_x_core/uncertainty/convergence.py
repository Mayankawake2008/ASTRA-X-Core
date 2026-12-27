"""Statistical convergence diagnostics for scientific samples."""

import math
from collections.abc import Iterable
from numbers import Real


def convergence_analysis(
    samples: Iterable[Real], checkpoints: Iterable[int] = (10, 100, 1000)
) -> list[dict]:
    """Calculate running statistics at selected sample counts.

    Standard error assumes independent observations.
    Uses Welford's online variance algorithm.
    """

    points = list(checkpoints)

    if not points:
        raise ValueError("At least one checkpoint is required.")

    for point in points:
        if isinstance(point, bool) or not isinstance(point, int):
            raise TypeError("Checkpoints must be integers.")

        if point < 2:
            raise ValueError("Checkpoints must be at least two.")

    points = sorted(set(points))
    requested = set(points)

    results = []
    count = 0
    running_mean = 0.0
    m2 = 0.0

    for value in samples:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise TypeError("Samples must contain real numbers.")

        value = float(value)

        if not math.isfinite(value):
            raise ValueError("Samples must contain finite values.")

        count += 1

        delta = value - running_mean
        running_mean += delta / count
        delta2 = value - running_mean
        m2 += delta * delta2

        if not math.isfinite(running_mean) or not math.isfinite(m2):
            raise OverflowError("Non-finite running statistics.")

        if count in requested:
            variance = max(0.0, m2 / (count - 1))
            std = math.sqrt(variance)

            results.append(
                {
                    "sample_count": count,
                    "mean": running_mean,
                    "sample_variance": variance,
                    "standard_deviation": std,
                    "standard_error": std / math.sqrt(count),
                }
            )

    if count < points[-1]:
        raise ValueError("Checkpoint exceeds available sample count.")

    return results

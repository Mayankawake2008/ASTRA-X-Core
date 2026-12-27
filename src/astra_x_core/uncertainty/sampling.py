"""Reproducible probability sampling for scientific analysis."""

import math
import random
from numbers import Real

MAX_SAMPLES = 1_000_000


def _validate_number(value: Real, name: str) -> float:
    """Validate a finite real number."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a real number.")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite.")

    return value


def _validate_count(count: int) -> int:
    """Validate the requested sample count."""
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("Sample count must be an integer.")

    if not 1 <= count <= MAX_SAMPLES:
        raise ValueError(f"Sample count must be between 1 and {MAX_SAMPLES}.")

    return count


def _create_rng(seed: int | None) -> random.Random:
    """Create an independent random number generator."""
    if seed is not None:
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("Seed must be an integer or None.")

    return random.Random(seed)


def _validate_samples(samples: list[float]) -> list[float]:
    """Reject non-finite generated samples."""
    if not all(math.isfinite(value) for value in samples):
        raise OverflowError("Sampling produced non-finite values.")

    return samples


def uniform_samples(
    low: Real,
    high: Real,
    count: int,
    *,
    seed: int | None = None,
) -> list[float]:
    """Generate samples from a uniform distribution."""
    low = _validate_number(low, "Lower bound")
    high = _validate_number(high, "Upper bound")
    count = _validate_count(count)

    if low >= high:
        raise ValueError("Lower bound must be below upper bound.")

    rng = _create_rng(seed)

    return _validate_samples([rng.uniform(low, high) for _ in range(count)])


def normal_samples(
    mean: Real,
    std: Real,
    count: int,
    *,
    seed: int | None = None,
) -> list[float]:
    """Generate samples from a normal distribution."""
    mean = _validate_number(mean, "Mean")
    std = _validate_number(std, "Standard deviation")
    count = _validate_count(count)

    if std <= 0:
        raise ValueError("Standard deviation must be positive.")

    rng = _create_rng(seed)

    return _validate_samples([rng.gauss(mean, std) for _ in range(count)])


def triangular_samples(
    low: Real,
    mode: Real,
    high: Real,
    count: int,
    *,
    seed: int | None = None,
) -> list[float]:
    """Generate samples from a triangular distribution."""
    low = _validate_number(low, "Lower bound")
    mode = _validate_number(mode, "Mode")
    high = _validate_number(high, "Upper bound")
    count = _validate_count(count)

    if low >= high:
        raise ValueError("Lower bound must be below upper bound.")

    if not low <= mode <= high:
        raise ValueError("Mode must lie between the bounds.")

    rng = _create_rng(seed)

    return _validate_samples([rng.triangular(low, high, mode) for _ in range(count)])

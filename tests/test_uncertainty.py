"""Check probability sampling, uncertainty propagation, and online convergence."""

import statistics

import pytest

from astra_x_core.uncertainty import (
    convergence_analysis,
    normal_samples,
    parallax_distance_uncertainty,
    propagation,
    triangular_samples,
    uniform_samples,
)


@pytest.mark.parametrize(
    ("sampler", "params", "expected_mean", "expected_std", "bounds"),
    [
        (uniform_samples, (0, 10), 5, 10 / 12**0.5, (0, 10)),
        (normal_samples, (100, 5), 100, 5, None),
        (triangular_samples, (0, 5, 10), 5, (100 / 24) ** 0.5, (0, 10)),
    ],
)
def test_distribution_properties(sampler, params, expected_mean, expected_std, bounds):
    data = sampler(*params, 10000, seed=42)
    assert len(data) == 10000
    assert data == sampler(*params, 10000, seed=42)
    assert data != sampler(*params, 10000, seed=43)
    # Broad statistical tolerances, rather than exact PRNG sequences.
    assert statistics.mean(data) == pytest.approx(expected_mean, abs=0.15)
    assert statistics.stdev(data) == pytest.approx(expected_std, rel=0.05)
    if bounds:
        assert min(data) >= bounds[0]
        assert max(data) <= bounds[1]


@pytest.mark.parametrize(
    ("function", "arguments", "kwargs", "error"),
    [
        (uniform_samples, (True, 10, 2), {}, TypeError),
        (normal_samples, (0, float("inf"), 2), {}, ValueError),
        (uniform_samples, (0, 1, True), {}, TypeError),
        (normal_samples, (0, 1, 0), {}, ValueError),
        (normal_samples, (0, 1, 1_000_001), {}, ValueError),
        (normal_samples, (0, 1, 2), {"seed": True}, TypeError),
        (uniform_samples, (1, 0, 2), {}, ValueError),
        (normal_samples, (0, -1, 2), {}, ValueError),
        (triangular_samples, (1, 1, 0, 2), {}, ValueError),
        (triangular_samples, (0, 11, 10, 2), {}, ValueError),
        (uniform_samples, (-1e308, 1e308, 2), {"seed": 42}, OverflowError),
    ],
)
def test_invalid_sampling(function, arguments, kwargs, error):
    with pytest.raises(error):
        function(*arguments, **kwargs)


def test_parallax_uncertainty_known_small_error_scale():
    # For d=1/p, first-order sigma_d is sigma_p / p^2 = 0.1 pc.
    result = parallax_distance_uncertainty(0.1, 0.001, 10000, seed=42)
    assert result == parallax_distance_uncertainty(0.1, 0.001, 10000, seed=42)
    assert result["nominal_distance_pc"] == 10
    assert result["mean_distance_pc"] == pytest.approx(10, abs=0.01)
    assert result["standard_deviation_pc"] == pytest.approx(0.1, rel=0.08)
    assert result["lower_distance_pc"] == pytest.approx(9.8, abs=0.03)
    assert result["upper_distance_pc"] == pytest.approx(10.2, abs=0.03)


@pytest.mark.parametrize(
    ("parallax", "uncertainty", "interval", "error"),
    [
        (True, 0.01, 95, TypeError),
        (0.1, True, 95, TypeError),
        (0, 0.001, 95, ValueError),
        (0.1, 0, 95, ValueError),
        (0.1, 0.02, 95, ValueError),
        (0.1, 0.001, True, TypeError),
        (0.1, 0.001, 100, ValueError),
    ],
)
def test_invalid_parallax_uncertainty(parallax, uncertainty, interval, error):
    with pytest.raises(error):
        parallax_distance_uncertainty(parallax, uncertainty, interval=interval)


def test_non_positive_parallax_sample_rejected(monkeypatch):
    # Force the extremely rare invalid Gaussian draw, without flaky sampling.
    monkeypatch.setattr(propagation, "normal_samples", lambda *a, **k: [-0.1, 0.1])
    with pytest.raises(ValueError, match="Non-positive"):
        parallax_distance_uncertainty(0.1, 0.001, 2, seed=42)


def test_convergence_checkpoints_agree_with_independent_statistics():
    values = [1000, 1002, 1001, 1003, 1004]
    results = convergence_analysis(iter(values), [5, 2, 5])
    assert [item["sample_count"] for item in results] == [2, 5]
    for item in results:
        count = item["sample_count"]
        prefix = values[:count]
        assert item["mean"] == pytest.approx(statistics.mean(prefix))
        assert item["sample_variance"] == pytest.approx(statistics.variance(prefix))
        assert item["standard_error"] == pytest.approx(
            statistics.stdev(prefix) / count**0.5
        )


@pytest.mark.parametrize(
    ("samples", "checkpoints", "error"),
    [
        ([1, 2], [], ValueError),
        ([1, 2], [True], TypeError),
        ([1, 2], [1], ValueError),
        ([1, True], [2], TypeError),
        ([1, float("nan")], [2], ValueError),
        ([1, 2], [3], ValueError),
        ([1e308, -1e308], [2], OverflowError),
    ],
)
def test_invalid_convergence(samples, checkpoints, error):
    with pytest.raises(error):
        convergence_analysis(samples, checkpoints)


@pytest.mark.parametrize(("count", "error"), [(1, ValueError), (True, TypeError)])
def test_distance_uncertainty_requires_a_valid_sample_count(count, error):
    with pytest.raises(error):
        parallax_distance_uncertainty(0.1, 0.001, count, seed=42)

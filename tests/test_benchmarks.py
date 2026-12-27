"""Automated analytical benchmark tests."""

import pytest

from astra_x_core.validation import (
    benchmark_summary,
    run_benchmarks,
)


@pytest.mark.parametrize(
    "result",
    run_benchmarks(),
    ids=lambda result: result["name"],
)
def test_analytical_benchmark(result):
    """Verify each analytical benchmark independently."""
    assert result["passed"], (
        f"{result['name']} failed: "
        f"calculated={result['calculated']}, "
        f"reference={result['reference']}"
    )


def test_benchmark_summary():
    summary = benchmark_summary()

    assert summary["total_benchmarks"] == 28
    assert summary["passed"] == 28
    assert summary["failed"] == 0
    assert summary["pass_rate_percent"] == 100.0
    assert summary["status"] == "PASS"


def test_benchmark_names_are_unique():
    results = run_benchmarks()
    names = [result["name"] for result in results]

    assert len(names) == len(set(names))


def test_benchmark_category_totals():
    summary = benchmark_summary()

    total = sum(category["total"] for category in summary["categories"].values())

    assert total == summary["total_benchmarks"]

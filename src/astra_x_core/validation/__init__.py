"""Scientific numerical validation and benchmarking."""

from .benchmarks import (
    benchmark_summary,
    run_benchmarks,
)
from .numerical import (
    absolute_error,
    percentage_error,
    relative_error,
    validate_result,
)

__all__ = [
    "absolute_error",
    "benchmark_summary",
    "percentage_error",
    "relative_error",
    "run_benchmarks",
    "validate_result",
]

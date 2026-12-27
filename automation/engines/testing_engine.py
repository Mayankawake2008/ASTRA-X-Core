"""Coordinate approved project verification operations."""

import time
from datetime import UTC, datetime

from automation.engines.command_runner import run_approved_command

VERIFICATION_ACTIONS = (
    "run_tests",
    "run_lint",
    "run_benchmarks",
    "measure_coverage",
    "check_format",
)


def run_verification_suite(
    *,
    approved: bool = False,
) -> dict:
    """Run the complete local verification suite."""

    if approved is not True:
        raise PermissionError("Verification approval is required.")

    started_at = datetime.now(UTC).isoformat()
    start = time.monotonic()

    results = []

    for action in VERIFICATION_ACTIONS:
        result = run_approved_command(
            action,
            approved=True,
        )

        results.append(result)

    passed = sum(result["status"] == "PASS" for result in results)

    failed = sum(result["status"] == "FAIL" for result in results)

    timed_out = sum(result["status"] == "TIMEOUT" for result in results)

    return {
        "suite_name": "ASTRA-X Core Verification",
        "started_at": started_at,
        "completed_at": datetime.now(UTC).isoformat(),
        "total_operations": len(results),
        "passed_operations": passed,
        "failed_operations": failed,
        "timed_out_operations": timed_out,
        "duration_seconds": round(time.monotonic() - start, 3),
        "overall_status": ("PASS" if passed == len(results) else "FAIL"),
        "results": results,
    }


def verification_summary(report: dict) -> dict:
    """Return a compact verification summary."""

    return {
        "suite_name": report["suite_name"],
        "total_operations": report["total_operations"],
        "passed_operations": report["passed_operations"],
        "failed_operations": report["failed_operations"],
        "timed_out_operations": report["timed_out_operations"],
        "duration_seconds": report["duration_seconds"],
        "overall_status": report["overall_status"],
        "operation_statuses": {
            result["action"]: result["status"] for result in report["results"]
        },
    }

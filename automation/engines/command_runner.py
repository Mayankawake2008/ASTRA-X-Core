"""Execute explicitly approved project verification commands."""

import json
import subprocess
import sys
import time

from automation.engines.file_manager import CONFIG_PATH, PROJECT_ROOT

APPROVED_COMMANDS = {
    "run_tests": (
        "-m",
        "pytest",
        "tests",
        "automation/tests",
        "-q",
    ),
    "run_lint": (
        "-m",
        "ruff",
        "check",
        "src",
        "tests",
        "automation",
    ),
    "check_format": (
        "-m",
        "ruff",
        "format",
        "src",
        "tests",
        "automation",
        "--check",
    ),
    "measure_coverage": (
        "-m",
        "pytest",
        "tests",
        "automation/tests",
        "--cov=astra_x_core",
        "--cov=automation.engines",
        "--cov=automation.controller",
        "--cov-report=term-missing",
    ),
    "run_benchmarks": (
        "-c",
        "from astra_x_core.validation import benchmark_summary; "
        "import json; "
        "s=benchmark_summary(); "
        "print(json.dumps(s,indent=2)); "
        "raise SystemExit(0 if s['status']=='PASS' else 1)",
    ),
}


def list_approved_commands() -> tuple[str, ...]:
    """Return supported verification operations."""
    return tuple(sorted(APPROVED_COMMANDS))


def run_approved_command(
    action: str,
    *,
    approved: bool = False,
) -> dict:
    """Execute a fixed verification command after approval."""

    if not isinstance(action, str):
        raise TypeError("Action must be a string.")

    if action not in APPROVED_COMMANDS:
        raise ValueError(f"Unsupported action: {action}")

    if approved is not True:
        raise PermissionError("Execution approval is required.")

    command = [
        sys.executable,
        *APPROVED_COMMANDS[action],
    ]

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    timeout = config["validation"]["command_timeout_seconds"]
    if type(timeout) is not int or not 1 <= timeout <= 3600:
        raise ValueError("Command timeout must be an integer from 1 to 3600.")
    start = time.monotonic()

    try:
        result = subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            shell=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )

        return {
            "action": action,
            "command": command,
            "return_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "duration_seconds": round(time.monotonic() - start, 3),
            "status": ("PASS" if result.returncode == 0 else "FAIL"),
        }

    except subprocess.TimeoutExpired:
        return {
            "action": action,
            "command": command,
            "return_code": None,
            "stdout": "",
            "stderr": "Command exceeded the timeout.",
            "duration_seconds": round(time.monotonic() - start, 3),
            "status": "TIMEOUT",
        }

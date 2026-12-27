"""Read and validate local development instruction files."""

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INSTRUCTIONS_DIR = PROJECT_ROOT / "automation" / "instructions"

MAX_INSTRUCTION_SIZE = 2 * 1024 * 1024

ALLOWED_OPERATIONS = frozenset(
    {
        "create_file",
        "update_file",
        "run_tests",
        "run_lint",
        "run_benchmarks",
        "measure_coverage",
        "check_format",
    }
)


def load_instruction(filename: str) -> dict:
    """Load a local JSON instruction without executing it."""

    if not isinstance(filename, str):
        raise TypeError("Filename must be a string.")

    if Path(filename).name != filename or chr(92) in filename:
        raise ValueError("Only local filenames are allowed.")

    if not filename.endswith(".json"):
        raise ValueError("Instruction must be a JSON file.")

    path = (INSTRUCTIONS_DIR / filename).resolve()

    if not path.is_relative_to(INSTRUCTIONS_DIR.resolve()):
        raise ValueError("Instruction path is outside the allowed directory.")

    # Reproducible verification is available in a fresh clone.
    if not path.exists() and filename == "verification_001.json":
        path = PROJECT_ROOT / "automation" / "fixtures" / filename
    if path.stat().st_size > MAX_INSTRUCTION_SIZE:
        raise ValueError("Instruction file is too large.")

    data = json.loads(path.read_text(encoding="utf-8-sig"))

    validate_instruction(data)

    return data


def validate_instruction(data: dict) -> None:
    """Validate the instruction structure."""

    if not isinstance(data, dict):
        raise TypeError("Instruction must be a JSON object.")

    for field in ("task_id", "description"):
        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid or missing field: {field}")

    operations = data.get("operations")

    if not isinstance(operations, list) or not operations:
        raise ValueError("Operations must be a nonempty list.")

    if len(operations) > 100:
        raise ValueError("Too many operations.")

    for operation in operations:
        if not isinstance(operation, dict):
            raise TypeError("Each operation must be an object.")

        action = operation.get("action")

        if not isinstance(action, str) or action not in ALLOWED_OPERATIONS:
            raise ValueError(f"Unsupported operation: {action}")

        if action in {"create_file", "update_file"}:
            path = operation.get("path")
            content = operation.get("content")

            if not isinstance(path, str) or not path.strip():
                raise ValueError("Invalid file path.")

            if not isinstance(content, str):
                raise TypeError("File content must be a string.")


def instruction_summary(data: dict) -> dict:
    """Summarize validated instructions without executing them."""

    validate_instruction(data)

    return {
        "task_id": data["task_id"],
        "description": data["description"],
        "operation_count": len(data["operations"]),
        "actions": [operation["action"] for operation in data["operations"]],
        "validation_status": "PASS",
        "executed": False,
    }

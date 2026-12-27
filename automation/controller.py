"""Central controller for ASTRA-X Core Automation."""

import argparse
import json
from datetime import UTC, datetime

from automation.engines.change_manager import apply_changes, plan_changes
from automation.engines.command_runner import run_approved_command
from automation.engines.file_manager import preview_file_operation
from automation.engines.instruction_processor import (
    instruction_summary,
    load_instruction,
)
from automation.engines.report_manager import save_report


def preview_instruction(filename: str) -> dict:
    """Validate and preview an instruction without execution."""

    instruction = load_instruction(filename)
    summary = instruction_summary(instruction)

    plan = plan_changes(instruction)
    operations = []

    for operation in instruction["operations"]:
        action = operation["action"]

        if action in {"create_file", "update_file"}:
            preview = preview_file_operation(
                action,
                operation["path"],
                operation["content"],
            )
        else:
            preview = {
                "action": action,
                "validation_status": "PASS",
                "executed": False,
            }

        operations.append(preview)

    return {
        "instruction": summary,
        "operations": operations,
        "mode": "PREVIEW",
        **plan,
        "executed": False,
    }


def execute_instruction(
    filename: str,
    *,
    approved: bool = False,
    approval_digest: str | None = None,
) -> dict:
    """Execute reviewed verification or a review-bound change batch."""

    if approved is not True:
        raise PermissionError("Explicit execution approval is required.")

    instruction = load_instruction(filename)

    preview_instruction(filename)

    if any(
        operation["action"]
        in {
            "create_file",
            "update_file",
        }
        for operation in instruction["operations"]
    ):
        changes = apply_changes(instruction, approval_digest=approval_digest)
        report = {
            "task_id": instruction["task_id"],
            "description": instruction["description"],
            **changes,
        }
        saved = save_report(report)
        return {**changes, "task_id": instruction["task_id"], "report": saved}

    started_at = datetime.now(UTC).isoformat()
    results = []

    for operation in instruction["operations"]:
        result = run_approved_command(
            operation["action"],
            approved=True,
        )

        results.append(result)

    passed = sum(result["status"] == "PASS" for result in results)

    report = {
        "task_id": instruction["task_id"],
        "description": instruction["description"],
        "started_at": started_at,
        "completed_at": datetime.now(UTC).isoformat(),
        "total_operations": len(results),
        "passed_operations": passed,
        "failed_operations": sum(result["status"] == "FAIL" for result in results),
        "timed_out_operations": sum(
            result["status"] == "TIMEOUT" for result in results
        ),
        "overall_status": ("PASS" if passed == len(results) else "FAIL"),
        "modified_files": [],
        "results": results,
    }

    saved = save_report(report)

    return {
        "task_id": report["task_id"],
        "total_operations": report["total_operations"],
        "passed_operations": passed,
        "overall_status": report["overall_status"],
        "report": saved,
    }


def main() -> int:
    """Provide the command-line automation interface."""

    parser = argparse.ArgumentParser(description="ASTRA-X Core Automation")

    parser.add_argument(
        "mode",
        choices=("preview", "execute"),
    )

    parser.add_argument("filename")

    parser.add_argument(
        "--approve",
        action="store_true",
        help="Approve reviewed verification commands.",
    )

    parser.add_argument("--digest", help="SHA-256 digest from change preview.")
    args = parser.parse_args()

    try:
        if args.mode == "preview":
            result = preview_instruction(args.filename)
        else:
            result = execute_instruction(
                args.filename,
                approved=args.approve,
                approval_digest=args.digest,
            )

        print(json.dumps(result, indent=4))

        if result.get("overall_status", "PASS") != "PASS":
            return 1

        return 0

    except Exception as error:
        print(
            json.dumps(
                {
                    "status": "ERROR",
                    "error_type": type(error).__name__,
                    "message": str(error),
                },
                indent=4,
            )
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())

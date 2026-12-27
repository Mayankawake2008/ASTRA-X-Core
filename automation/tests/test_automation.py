"""Integration tests for ASTRA-X Core Automation."""

import pytest

from automation.controller import (
    execute_instruction,
    preview_instruction,
)
from automation.engines.command_runner import (
    list_approved_commands,
    run_approved_command,
)
from automation.engines.file_manager import (
    validate_file_content,
    validate_file_path,
)
from automation.engines.instruction_processor import (
    instruction_summary,
    validate_instruction,
)
from automation.engines.recovery_manager import restore_backup
from automation.engines.testing_engine import run_verification_suite


def test_valid_instruction():
    instruction = {
        "task_id": "integration_test",
        "description": "Integration verification",
        "operations": [
            {"action": "run_tests"},
            {"action": "run_lint"},
        ],
    }

    result = instruction_summary(instruction)

    assert result["validation_status"] == "PASS"
    assert result["operation_count"] == 2
    assert result["executed"] is False


@pytest.mark.parametrize(
    "action",
    [
        "arbitrary_command",
        "delete_file",
        "upload_file",
        "install_package",
    ],
)
def test_unsupported_instruction(action):
    with pytest.raises(ValueError):
        validate_instruction(
            {
                "task_id": "security_test",
                "description": "Unsupported operation",
                "operations": [{"action": action}],
            }
        )


@pytest.mark.parametrize(
    "path",
    [
        "../outside.py",
        ".git/config.txt",
        ".venv/example.py",
        "automation/controller.py",
        "tests/example.exe",
        "C:/outside.py",
    ],
)
def test_protected_paths(path):
    with pytest.raises(ValueError):
        validate_file_path(path)


def test_valid_project_path():
    target = validate_file_path("tests/test_constants.py")
    assert target.name == "test_constants.py"
    assert target.is_file()


def test_content_size():
    assert validate_file_content("ASTRA-X") == 7


def test_oversized_content():
    with pytest.raises(ValueError):
        validate_file_content("x" * 1048577)


def test_approved_commands():
    assert len(list_approved_commands()) == 5


def test_command_requires_approval():
    with pytest.raises(PermissionError):
        run_approved_command("run_tests")


def test_unknown_command():
    with pytest.raises(ValueError):
        run_approved_command(
            "arbitrary_command",
            approved=True,
        )


def test_recovery_requires_approval():
    with pytest.raises(PermissionError):
        restore_backup("example")


def test_verification_requires_approval():
    with pytest.raises(PermissionError):
        run_verification_suite()


def test_controller_requires_approval():
    with pytest.raises(PermissionError):
        execute_instruction("verification_001.json")


def test_controller_preview():
    result = preview_instruction("verification_001.json")

    assert result["mode"] == "PREVIEW"
    assert result["executed"] is False
    assert len(result["operations"]) == 5

    assert all(operation["executed"] is False for operation in result["operations"])

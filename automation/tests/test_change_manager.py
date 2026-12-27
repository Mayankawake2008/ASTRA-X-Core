"""Exercise transactional change handling in isolated temporary projects."""

import json
from pathlib import Path

import pytest

from automation.engines import backup_manager, change_manager, file_manager


@pytest.fixture
def project(tmp_path, monkeypatch):
    config = tmp_path / "automation" / "config" / "settings.json"
    config.parent.mkdir(parents=True)
    config.write_bytes(file_manager.CONFIG_PATH.read_bytes())
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "existing.txt").write_bytes(b"before\r\n")
    monkeypatch.setattr(file_manager, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(file_manager, "CONFIG_PATH", config)
    monkeypatch.setattr(backup_manager, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(backup_manager, "BACKUP_ROOT", tmp_path / "automation/backups")
    return tmp_path


def task():
    return {
        "task_id": "change_demo",
        "description": "Temporary test batch",
        "operations": [
            {
                "action": "update_file",
                "path": "tests/existing.txt",
                "content": "after\n",
            },
            {
                "action": "create_file",
                "path": "docs/new.md",
                "content": "example\n",
            },
        ],
    }


def digest(instruction):
    return change_manager.plan_changes(instruction)["approval_digest"]


def test_preview_does_not_modify(project):
    plan = change_manager.plan_changes(task())
    assert len(plan["approval_digest"]) == 64
    assert "-before" in plan["changes"][0]["diff"]
    assert "+after" in plan["changes"][0]["diff"]
    assert (project / "tests/existing.txt").read_bytes() == b"before\r\n"
    assert not (project / "docs/new.md").exists()


def test_apply_success(project, monkeypatch):
    calls = []

    def run(action, *, approved):
        assert approved
        calls.append(action)
        return {"action": action, "status": "PASS"}

    monkeypatch.setattr(change_manager, "run_approved_command", run)
    instruction = task()
    result = change_manager.apply_changes(
        instruction, approval_digest=digest(instruction)
    )
    assert result["overall_status"] == "PASS"
    assert result["rollback_status"] == "NOT_NEEDED"
    assert calls == list(change_manager.VERIFICATION_ACTIONS)
    assert (project / "tests/existing.txt").read_bytes() == b"after\n"
    assert (project / "docs/new.md").read_bytes() == b"example\n"
    assert (
        backup_manager.verify_backup(result["backup_id"])["integrity_status"] == "PASS"
    )
    assert not (project / "automation/state/changes.lock").exists()


@pytest.mark.parametrize("status", ["FAIL", "TIMEOUT"])
def test_failed_verification_rolls_back(project, monkeypatch, status):
    def run(action, *, approved):
        return {"action": action, "status": status}

    monkeypatch.setattr(change_manager, "run_approved_command", run)
    instruction = task()
    result = change_manager.apply_changes(
        instruction, approval_digest=digest(instruction)
    )
    assert result["overall_status"] == "FAIL"
    assert result["rollback_status"] == "PASS"
    assert (project / "tests/existing.txt").read_bytes() == b"before\r\n"
    assert not (project / "docs/new.md").exists()


def test_stale_digest_is_rejected(project):
    instruction = task()
    token = digest(instruction)
    (project / "tests/existing.txt").write_text("external edit")
    with pytest.raises(PermissionError):
        change_manager.apply_changes(instruction, approval_digest=token)
    assert (project / "tests/existing.txt").read_text() == "external edit"
    assert not (project / "docs/new.md").exists()


def test_changed_instruction_is_rejected(project):
    instruction = task()
    token = digest(instruction)
    instruction["operations"][0]["content"] = "different"
    with pytest.raises(PermissionError):
        change_manager.apply_changes(instruction, approval_digest=token)


def test_duplicate_target_is_rejected(project):
    instruction = task()
    instruction["operations"].append(instruction["operations"][0])
    with pytest.raises(ValueError, match="Duplicate"):
        digest(instruction)


def test_recovery_preserves_conflicting_edit(project, monkeypatch):
    def run(action, *, approved):
        (project / "tests/existing.txt").write_text("independent change")
        return {"action": action, "status": "FAIL"}

    monkeypatch.setattr(change_manager, "run_approved_command", run)
    instruction = task()
    result = change_manager.apply_changes(
        instruction, approval_digest=digest(instruction)
    )
    assert result["overall_status"] == "ROLLBACK_INCOMPLETE"
    assert result["rollback_errors"]
    assert (project / "tests/existing.txt").read_text() == "independent change"
    assert not (project / "docs/new.md").exists()


def test_concurrent_lock_rejected(project):
    state = project / "automation/state"
    state.mkdir()
    lock = state / "changes.lock"
    lock.write_text("existing")
    instruction = task()
    with pytest.raises(FileExistsError):
        change_manager.apply_changes(instruction, approval_digest=digest(instruction))
    assert lock.read_text() == "existing"


@pytest.mark.parametrize(
    "path",
    [
        "tests/NUL.txt",
        "tests/COM1.py",
        "tests/LPT².txt",
        "tests/a.py:stream",
        "tests/../outside.py",
        r"tests\..\outside.py",
        r"C:\outside.py",
        "/outside.py",
        "tests/dir./file.py",
        "tests//file.py",
    ],
)
def test_portable_path_checks(project, path):
    with pytest.raises(ValueError):
        file_manager.validate_file_path(path)


def test_backup_detects_tampering(project):
    backup = backup_manager.create_backup(["tests/existing.txt"])
    directory = Path(backup_manager.BACKUP_ROOT) / backup["backup_id"]
    manifest = json.loads((directory / "manifest.json").read_text())
    (directory / manifest["files"][0]["backup_file"]).write_bytes(b"altered")
    with pytest.raises(ValueError, match="mismatch"):
        backup_manager.verify_backup(backup["backup_id"])

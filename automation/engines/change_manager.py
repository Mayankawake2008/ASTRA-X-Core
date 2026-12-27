"""Plan and apply trusted local changes with review-bound approval and recovery."""

import difflib
import hashlib
import json
import os
import tempfile

from automation.engines import file_manager
from automation.engines.backup_manager import create_backup, verify_backup
from automation.engines.command_runner import run_approved_command
from automation.engines.instruction_processor import validate_instruction
from automation.engines.testing_engine import VERIFICATION_ACTIONS


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _read(path):
    return path.read_bytes() if path.exists() else None


def _write(path, data, *, create=False):
    """Stage bytes in the target directory before installing them."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temp = handle.name
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        if create:
            # Fail rather than overwrite if a file appeared since preview.
            os.link(temp, path)
        else:
            os.replace(temp, path)
    finally:
        if temp and os.path.exists(temp):
            os.unlink(temp)


def plan_changes(instruction):
    """Return review data and a SHA-256 token tied to proposed and old content."""
    validate_instruction(instruction)
    changes = []
    seen = set()
    for operation in instruction["operations"]:
        if operation["action"] not in {"create_file", "update_file"}:
            continue
        preview = file_manager.preview_file_operation(
            operation["action"], operation["path"], operation["content"]
        )
        relative = preview["relative_path"]
        if relative.casefold() in seen:
            raise ValueError("Duplicate target path.")
        seen.add(relative.casefold())
        path = file_manager.validate_file_path(relative)
        old = _read(path)
        new = operation["content"].encode("utf-8")
        before = old.decode("utf-8") if old is not None else ""
        after = new.decode("utf-8")
        preview.update(
            before_sha256=_digest(old) if old is not None else None,
            after_sha256=_digest(new),
            diff="".join(
                difflib.unified_diff(
                    before.splitlines(keepends=True),
                    after.splitlines(keepends=True),
                    fromfile=f"a/{relative}" if old is not None else "/dev/null",
                    tofile=f"b/{relative}",
                )
            ),
        )
        changes.append(preview)
    bound = json.dumps(
        {"instruction": instruction, "changes": changes},
        sort_keys=True,
        ensure_ascii=True,
    ).encode()
    return {"changes": changes, "approval_digest": _digest(bound)}


def apply_changes(instruction, *, approval_digest):
    """Apply one reviewed batch and run every verification action.

    Roll back only files changed by this batch, if their bytes still match.
    This is not a sandbox; reviewed Python code runs with your permissions.
    """
    root = file_manager.PROJECT_ROOT
    state = root / "automation" / "state"
    if file_manager.is_link(state):
        raise ValueError("Linked state directory is prohibited.")
    state.mkdir(parents=True, exist_ok=True)
    lock = state / "changes.lock"
    with lock.open("x", encoding="utf-8") as handle:
        handle.write("ASTRA-X Core change transaction\n")
    try:
        return _apply_locked(instruction, approval_digest)
    finally:
        lock.unlink()


def _apply_locked(instruction, approval_digest):
    plan = plan_changes(instruction)
    if not approval_digest or approval_digest != plan["approval_digest"]:
        raise PermissionError("Preview changed or review digest is missing.")
    changes = plan["changes"]
    if not changes:
        raise ValueError("No file changes to apply.")
    paths = [change["relative_path"] for change in changes]
    content = [
        op["content"].encode("utf-8")
        for op in instruction["operations"]
        if op["action"] in {"create_file", "update_file"}
    ]
    originals = [_read(file_manager.validate_file_path(path)) for path in paths]
    for original, change in zip(originals, changes, strict=True):
        if (_digest(original) if original is not None else None) != change[
            "before_sha256"
        ]:
            raise ValueError("A reviewed file changed before backup.")
    backup = create_backup(paths)
    verify_backup(backup["backup_id"])
    for record, change in zip(backup["files"], changes, strict=True):
        if record["sha256"] != change["before_sha256"]:
            raise ValueError("A reviewed file changed during backup.")
    applied = []
    results = []
    errors = []
    rollback_errors = []
    try:
        for path, old, new in zip(paths, originals, content, strict=True):
            target = file_manager.validate_file_path(path)
            if _read(target) != old:
                raise ValueError(f"File changed after approval: {path}")
            _write(target, new, create=old is None)
            applied.append((path, old, new))
        for action in VERIFICATION_ACTIONS:
            results.append(run_approved_command(action, approved=True))
        if any(result["status"] != "PASS" for result in results):
            raise RuntimeError("Mandatory verification failed.")
        for path, _, new in applied:
            if _read(file_manager.validate_file_path(path)) != new:
                raise RuntimeError(f"Verification changed a reviewed file: {path}")
    except (Exception, KeyboardInterrupt) as error:
        errors.append(f"{type(error).__name__}: {error}")
        for path, old, new in reversed(applied):
            try:
                target = file_manager.validate_file_path(path)
                if _read(target) != new:
                    raise ValueError("File changed independently; not overwritten.")
                if old is None:
                    target.unlink()
                else:
                    _write(target, old)
            except Exception as rollback_error:
                rollback_errors.append(f"{path}: {rollback_error}")
    return {
        "backup_id": backup["backup_id"],
        "approval_digest": approval_digest,
        "overall_status": (
            "PASS"
            if not errors
            else "ROLLBACK_INCOMPLETE"
            if rollback_errors
            else "FAIL"
        ),
        "rollback_status": (
            "NOT_NEEDED" if not errors else "INCOMPLETE" if rollback_errors else "PASS"
        ),
        "modified_files": paths if not errors else [],
        "attempted_files": [path for path, _, _ in applied],
        "errors": errors,
        "rollback_errors": rollback_errors,
        "results": results,
    }

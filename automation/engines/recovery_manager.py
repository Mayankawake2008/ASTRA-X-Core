"""Controlled restoration of previously backed-up files."""

import json
import os
import tempfile

from automation.engines.backup_manager import (
    BACKUP_ROOT,
    calculate_sha256,
    create_backup,
    verify_backup,
)
from automation.engines.file_manager import (
    validate_file_path,
)


def preview_restoration(backup_id: str) -> dict:
    """Preview a restoration without changing files."""

    verify_backup(backup_id)

    backup_dir = BACKUP_ROOT / backup_id

    manifest = json.loads((backup_dir / "manifest.json").read_text(encoding="utf-8"))

    operations = []

    for record in manifest["files"]:
        target = validate_file_path(record["relative_path"])

        if record["originally_existed"]:
            action = "restore_original"

            if target.exists():
                current_hash = calculate_sha256(target.read_bytes())

                if current_hash == record["sha256"]:
                    action = "unchanged"

        elif target.exists():
            action = "manual_review_required"

        else:
            action = "unchanged"

        operations.append(
            {
                "relative_path": record["relative_path"],
                "action": action,
            }
        )

    return {
        "backup_id": backup_id,
        "operations": operations,
        "executed": False,
    }


def restore_backup(
    backup_id: str,
    *,
    approved: bool = False,
) -> dict:
    """Restore existing originals after explicit approval."""

    if approved is not True:
        raise PermissionError("Explicit restoration approval is required.")

    preview = preview_restoration(backup_id)

    backup_dir = BACKUP_ROOT / backup_id

    manifest = json.loads((backup_dir / "manifest.json").read_text(encoding="utf-8"))

    pending = [
        item["relative_path"]
        for item in preview["operations"]
        if item["action"] == "restore_original"
    ]

    safety_backup = None

    if pending:
        safety_backup = create_backup(pending)["backup_id"]

    restored = []
    skipped = []

    for record, operation in zip(
        manifest["files"],
        preview["operations"],
        strict=True,
    ):
        relative_path = record["relative_path"]

        if operation["action"] != "restore_original":
            skipped.append(operation)
            continue

        target = validate_file_path(relative_path)

        source = backup_dir / record["backup_file"]

        data = source.read_bytes()

        if calculate_sha256(data) != record["sha256"]:
            raise ValueError("Backup checksum mismatch.")

        target.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                dir=target.parent,
                delete=False,
            ) as temporary:
                temporary_path = temporary.name
                temporary.write(data)
                temporary.flush()
                os.fsync(temporary.fileno())

            os.replace(temporary_path, target)

        finally:
            if temporary_path and os.path.exists(temporary_path):
                os.unlink(temporary_path)

        restored.append(relative_path)

    return {
        "backup_id": backup_id,
        "safety_backup_id": safety_backup,
        "restored_files": restored,
        "skipped_files": skipped,
        "executed": True,
    }

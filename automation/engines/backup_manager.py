"""Create and verify local project file backups."""

import hashlib
import json
from datetime import UTC, datetime
from uuid import uuid4

from automation.engines.file_manager import (
    PROJECT_ROOT,
    validate_file_path,
)

BACKUP_ROOT = PROJECT_ROOT / "automation" / "backups"


def calculate_sha256(data: bytes) -> str:
    """Calculate a SHA-256 integrity checksum."""
    return hashlib.sha256(data).hexdigest()


def create_backup(relative_paths: list[str]) -> dict:
    """Back up approved project files before modification."""

    if not isinstance(relative_paths, list) or not relative_paths:
        raise ValueError("A nonempty list of paths is required.")

    targets = [validate_file_path(path) for path in relative_paths]

    if len(targets) != len(set(targets)):
        raise ValueError("Duplicate backup paths.")

    backup_id = uuid4().hex
    backup_dir = BACKUP_ROOT / backup_id
    backup_dir.mkdir(parents=True, exist_ok=False)

    manifest = {
        "backup_id": backup_id,
        "created_at": datetime.now(UTC).isoformat(),
        "files": [],
    }

    for index, target in enumerate(targets):
        record = {
            "relative_path": target.relative_to(PROJECT_ROOT).as_posix(),
            "originally_existed": target.exists(),
            "backup_file": None,
            "sha256": None,
            "size_bytes": 0,
        }

        if target.exists():
            data = target.read_bytes()
            backup_name = f"{index:04d}.bak"

            (backup_dir / backup_name).write_bytes(data)

            record["backup_file"] = backup_name
            record["sha256"] = calculate_sha256(data)
            record["size_bytes"] = len(data)

        manifest["files"].append(record)

    (backup_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=4),
        encoding="utf-8",
    )

    return manifest


def verify_backup(backup_id: str) -> dict:
    """Verify stored backup integrity."""

    if (
        not isinstance(backup_id, str)
        or len(backup_id) != 32
        or any(c not in "0123456789abcdef" for c in backup_id)
    ):
        raise ValueError("Invalid backup ID.")

    backup_dir = BACKUP_ROOT / backup_id

    if backup_dir.is_symlink() or backup_dir.is_junction():
        raise ValueError("Linked backup directories are prohibited.")

    manifest = json.loads((backup_dir / "manifest.json").read_text(encoding="utf-8"))

    if manifest["backup_id"] != backup_id:
        raise ValueError("Backup ID mismatch.")

    verified = 0
    missing_originals = 0

    for index, record in enumerate(manifest["files"]):
        validate_file_path(record["relative_path"])

        if not record["originally_existed"]:
            missing_originals += 1
            continue

        expected_name = f"{index:04d}.bak"

        if record["backup_file"] != expected_name:
            raise ValueError("Invalid backup filename.")

        path = backup_dir / expected_name

        if path.is_symlink() or not path.is_file():
            raise ValueError("Invalid backup file.")

        data = path.read_bytes()

        if len(data) != record["size_bytes"]:
            raise ValueError("Backup size mismatch.")

        if calculate_sha256(data) != record["sha256"]:
            raise ValueError("Backup checksum mismatch.")

        verified += 1

    return {
        "backup_id": backup_id,
        "verified_files": verified,
        "originally_missing_files": missing_originals,
        "integrity_status": "PASS",
    }

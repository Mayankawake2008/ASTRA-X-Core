"""Restricted project file management."""

import json
import re
import stat
from pathlib import Path, PureWindowsPath

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "automation/config/settings.json"


def load_security_settings() -> dict:
    """Read project security configuration."""
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    return config["security"]


def is_link(path: Path) -> bool:
    """Reject symlinks and Windows junctions across supported Python versions."""
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        return True
    try:
        attributes = getattr(path.lstat(), "st_file_attributes", 0)
    except FileNotFoundError:
        return False
    return bool(attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def validate_file_path(relative_path: str) -> Path:
    """Validate a proposed project file location."""
    if not isinstance(relative_path, str):
        raise TypeError("File path must be a string.")

    if not relative_path.strip():
        raise ValueError("File path cannot be empty.")

    # Interpret Windows syntax consistently even on POSIX CI.
    windows_path = PureWindowsPath(relative_path)
    if windows_path.drive or windows_path.anchor:
        raise ValueError("Absolute paths are prohibited.")

    parts = relative_path.replace(chr(92), "/").split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise ValueError("Empty or traversal path components are prohibited.")
    for part in parts:
        if any(c in '<>:"|?*' or ord(c) < 32 for c in part):
            raise ValueError("Invalid path component.")
        if part.endswith((" ", ".")) or re.fullmatch(
            r"(?i:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])",
            part.split(".")[0].rstrip(" "),
        ):
            raise ValueError("Reserved filenames are prohibited.")
    path = Path(*parts)

    settings = load_security_settings()

    candidate = PROJECT_ROOT

    for part in path.parts:
        candidate = candidate / part

        if is_link(candidate):
            raise ValueError("Linked paths are prohibited.")

    target = candidate.resolve()

    if not target.is_relative_to(PROJECT_ROOT):
        raise ValueError("Path is outside the project.")

    protected = [
        (PROJECT_ROOT / directory).resolve()
        for directory in settings["protected_directories"]
    ]

    if any(target.is_relative_to(item) for item in protected):
        raise ValueError("Protected directory access is prohibited.")

    allowed = [
        (PROJECT_ROOT / directory).resolve()
        for directory in settings["allowed_write_directories"]
    ]

    if not any(target.is_relative_to(item) for item in allowed):
        raise ValueError("Directory is not approved for writing.")

    if target.suffix.lower() not in settings["allowed_file_extensions"]:
        raise ValueError("File extension is not permitted.")

    if target.exists() and not target.is_file():
        raise ValueError("Target must be a regular file.")

    return target


def validate_file_content(content: str) -> int:
    """Validate content and return its UTF-8 size."""
    if not isinstance(content, str):
        raise TypeError("File content must be a string.")

    size = len(content.encode("utf-8"))
    settings = load_security_settings()

    if size > settings["maximum_file_size_bytes"]:
        raise ValueError("File content exceeds the permitted size.")

    return size


def preview_file_operation(
    action: str,
    relative_path: str,
    content: str,
) -> dict:
    """Preview a proposed change without modifying files."""
    if action not in {"create_file", "update_file"}:
        raise ValueError("Unsupported file operation.")

    target = validate_file_path(relative_path)
    size = validate_file_content(content)

    exists = target.exists()

    if action == "create_file" and exists:
        raise FileExistsError("Target file already exists.")

    if action == "update_file" and not exists:
        raise FileNotFoundError("Target file does not exist.")

    return {
        "action": action,
        "relative_path": target.relative_to(PROJECT_ROOT).as_posix(),
        "file_exists": exists,
        "content_size_bytes": size,
        "validation_status": "PASS",
        "executed": False,
    }

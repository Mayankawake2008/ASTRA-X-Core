"""Generate consolidated local automation reports."""

import json
from datetime import UTC, datetime
from uuid import uuid4

from automation.engines.file_manager import PROJECT_ROOT

REPORT_ROOT = PROJECT_ROOT / "automation" / "reports"


def save_report(report: dict) -> dict:
    """Save a verification report without overwriting files."""

    if not isinstance(report, dict):
        raise TypeError("Report must be a dictionary.")

    if REPORT_ROOT.is_symlink() or REPORT_ROOT.is_junction():
        raise ValueError("Linked report directories are prohibited.")

    REPORT_ROOT.mkdir(parents=True, exist_ok=True)

    report_id = uuid4().hex
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")

    filename = f"report_{timestamp}_{report_id[:8]}.json"
    path = REPORT_ROOT / filename

    payload = {
        "report_id": report_id,
        "generated_at": datetime.now(UTC).isoformat(),
        "automation_name": "ASTRA-X Core Automation",
        "automation_version": "1.0.0",
        "report": report,
    }

    content = json.dumps(
        payload,
        indent=4,
        ensure_ascii=False,
        allow_nan=False,
    )

    with path.open("x", encoding="utf-8") as file:
        file.write(content)

    return {
        "report_id": report_id,
        "filename": filename,
        "relative_path": path.relative_to(PROJECT_ROOT).as_posix(),
        "size_bytes": path.stat().st_size,
        "status": "SAVED",
    }


def load_report(filename: str) -> dict:
    """Read a previously generated local report."""

    if not isinstance(filename, str):
        raise TypeError("Filename must be a string.")

    from pathlib import Path

    if Path(filename).name != filename:
        raise ValueError("Only local filenames are allowed.")

    if not filename.endswith(".json"):
        raise ValueError("Report must be a JSON file.")

    path = REPORT_ROOT / filename

    if path.is_symlink() or not path.is_file():
        raise ValueError("Invalid report file.")

    if not path.resolve().is_relative_to(REPORT_ROOT.resolve()):
        raise ValueError("Report path is outside the directory.")

    return json.loads(path.read_text(encoding="utf-8"))

"""Scientific evidence documentation completeness."""

from collections.abc import Mapping

REQUIRED_EVIDENCE_FIELDS = (
    "title",
    "source",
    "methodology",
    "assumptions",
    "limitations",
    "validation",
    "reproducibility",
    "reference",
)


def assess_completeness(
    record: Mapping,
) -> dict:
    """Assess completeness of an evidence record."""

    if not isinstance(record, Mapping):
        raise TypeError("Evidence record must be a mapping.")

    present = []
    missing = []

    for field in REQUIRED_EVIDENCE_FIELDS:
        value = record.get(field)

        if isinstance(value, str) and value.strip():
            present.append(field)
        else:
            missing.append(field)

    total = len(REQUIRED_EVIDENCE_FIELDS)

    return {
        "total_required_fields": total,
        "present_count": len(present),
        "missing_count": len(missing),
        "present_fields": present,
        "missing_fields": missing,
        "completeness_percent": len(present) / total * 100,
        "complete": not missing,
    }

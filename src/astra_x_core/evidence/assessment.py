"""Transparent scientific evidence assessment."""

import math
from collections.abc import Mapping
from numbers import Real

EVIDENCE_WEIGHTS = {
    "source_credibility": 0.25,
    "methodological_transparency": 0.25,
    "reproducibility": 0.20,
    "independent_validation": 0.20,
    "documentation_completeness": 0.10,
}


def _validate_score(value: Real, name: str) -> float:
    """Validate an evidence assessment score."""

    if isinstance(value, bool) or not isinstance(value, Real):
        raise TypeError(f"{name} must be a real number.")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite.")

    if not 0 <= value <= 100:
        raise ValueError(f"{name} must be between 0 and 100.")

    return value


def evidence_grade(score: Real) -> str:
    """Return a descriptive evidence rubric grade."""

    score = _validate_score(score, "Evidence score")

    if score >= 90:
        return "Very strong"

    if score >= 75:
        return "Strong"

    if score >= 60:
        return "Moderate"

    if score >= 40:
        return "Limited"

    return "Weak"


def assess_evidence(
    scores: Mapping[str, Real],
) -> dict:
    """Calculate a weighted evidence assessment.

    Scores are supplied by the evaluator and do not
    independently establish scientific validity.
    """

    if not isinstance(scores, Mapping):
        raise TypeError("Scores must be a mapping.")

    expected = set(EVIDENCE_WEIGHTS)
    provided = set(scores)

    missing = expected - provided
    unexpected = provided - expected

    if missing:
        raise ValueError(f"Missing evidence dimensions: {missing}")

    if unexpected:
        raise ValueError(f"Unexpected evidence dimensions: {unexpected}")

    dimensions = {}

    for name, weight in EVIDENCE_WEIGHTS.items():
        score = _validate_score(scores[name], name)

        dimensions[name] = {
            "score": score,
            "weight": weight,
            "weighted_score": score * weight,
        }

    overall_score = math.fsum(item["weighted_score"] for item in dimensions.values())

    return {
        "overall_score": overall_score,
        "grade": evidence_grade(overall_score),
        "dimensions": dimensions,
        "method": "Weighted evidence assessment",
        "independently_verified": False,
        "limitation": (
            "Evaluator-supplied scores are subjective "
            "and do not establish scientific validity."
        ),
    }

"""Test documentation completeness and subjective evidence rubric arithmetic."""

import math

import pytest

from astra_x_core.evidence import (
    EVIDENCE_WEIGHTS,
    REQUIRED_EVIDENCE_FIELDS,
    assess_completeness,
    assess_evidence,
    evidence_grade,
)


@pytest.mark.parametrize(
    ("score", "grade"),
    [
        (0, "Weak"),
        (39.99, "Weak"),
        (40, "Limited"),
        (60, "Moderate"),
        (75, "Strong"),
        (90, "Very strong"),
        (100, "Very strong"),
    ],
)
def test_rubric_boundaries(score, grade):
    assert evidence_grade(score) == grade


@pytest.mark.parametrize(
    ("value", "error"),
    [
        (True, TypeError),
        ("90", TypeError),
        (float("nan"), ValueError),
        (-1, ValueError),
        (101, ValueError),
    ],
)
def test_invalid_grade(value, error):
    with pytest.raises(error):
        evidence_grade(value)


def test_weighted_score_and_limitations():
    scores = {
        "source_credibility": 90,
        "methodological_transparency": 85,
        "reproducibility": 95,
        "independent_validation": 80,
        "documentation_completeness": 100,
    }
    result = assess_evidence(scores)
    assert math.fsum(EVIDENCE_WEIGHTS.values()) == pytest.approx(1)
    assert result["overall_score"] == pytest.approx(88.75)
    assert result["grade"] == "Strong"
    assert result["independently_verified"] is False
    assert "subjective" in result["limitation"]
    assert result["dimensions"]["source_credibility"]["weighted_score"] == 22.5


def test_reject_invalid_evidence_record():
    with pytest.raises(TypeError):
        assess_evidence([])
    with pytest.raises(ValueError, match="Missing"):
        assess_evidence({})
    scores = dict.fromkeys(EVIDENCE_WEIGHTS, 50)
    with pytest.raises(ValueError, match="Unexpected"):
        assess_evidence({**scores, "extra": 50})
    scores["source_credibility"] = -1
    with pytest.raises(ValueError):
        assess_evidence(scores)


def test_completeness_counts_meaningful_text_only():
    result = assess_completeness({"title": "Test", "source": " ", "methodology": 5})
    assert result["present_fields"] == ["title"]
    assert result["missing_count"] == 7
    assert result["completeness_percent"] == 12.5
    assert not result["complete"]
    complete = assess_completeness(dict.fromkeys(REQUIRED_EVIDENCE_FIELDS, "example"))
    assert complete["complete"]
    assert complete["completeness_percent"] == 100
    with pytest.raises(TypeError):
        assess_completeness([])

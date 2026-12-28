"""Educational evidence and documentation assessment."""

from astra_x_core.evidence import assess_completeness, assess_evidence


def main() -> None:
    print("ASTRA-X Core - Evidence Assessment Demo")
    print("---------------------------------------")

    record = {
        "title": "Hypothetical stellar distance study",
        "source": "Synthetic educational example",
        "methodology": "Inverse parallax calculation",
        "assumptions": "Positive parallax with small uncertainty",
        "limitations": "Not a general statistical distance estimator",
        "validation": "Analytical consistency checks only",
        "reproducibility": "Documented inputs and calculation procedure",
        "reference": "Illustrative reference metadata",
    }

    completeness = assess_completeness(record)

    print("\nDocumentation completeness:")
    print(f"Required fields: {completeness['total_required_fields']}")
    print(f"Present fields: {completeness['present_count']}")
    print(f"Missing fields: {completeness['missing_count']}")
    print(f"Completeness: {completeness['completeness_percent']:.1f}%")
    print(f"Complete: {completeness['complete']}")

    scores = {
        "source_credibility": 80,
        "methodological_transparency": 90,
        "reproducibility": 85,
        "independent_validation": 0,
        "documentation_completeness": 100,
    }

    result = assess_evidence(scores)

    print("\nIllustrative evaluator-supplied scores:")

    for name, dimension in result["dimensions"].items():
        print(
            f"{name}: {dimension['score']:.1f}/100 (weight: {dimension['weight']:.0%})"
        )

    print(f"\nOverall evidence score: {result['overall_score']:.2f}/100")
    print(f"Evidence grade: {result['grade']}")
    print(f"Independently verified: {result['independently_verified']}")

    print("\nScientific limitations:")
    print("These scores are hypothetical and evaluator-supplied.")
    print("The rubric is heuristic and not empirically calibrated.")
    print("Complete documentation does not prove scientific correctness.")
    print(result["limitation"])


if __name__ == "__main__":
    main()

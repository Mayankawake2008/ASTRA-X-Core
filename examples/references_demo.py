"""Educational scientific reference management."""

from pathlib import Path

from astra_x_core.references import ReferenceRegistry, format_citation


def main() -> None:
    print("ASTRA-X Core - Scientific References Demo")
    print("-----------------------------------------")

    catalogue = (
        Path(__file__).resolve().parents[1] / "docs" / "scientific_references.json"
    )

    registry = ReferenceRegistry.from_json(catalogue)

    print(f"\nTotal registered references: {len(registry)}")

    reference_ids = (
        "CODATA-2022",
        "IAU-2012-B2",
        "IAU-2015-B3",
        "BAILER-JONES-2015",
    )

    for reference_id in reference_ids:
        reference = registry.get(reference_id)
        print(f"\nReference ID: {reference_id}")
        print(format_citation(reference))

    print("\nScientific limitations:")
    print("Reference metadata does not establish scientific validity.")
    print("Citation formatting does not verify source authenticity.")
    print("Listed organizations do not endorse this software.")


if __name__ == "__main__":
    main()

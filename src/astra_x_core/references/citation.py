"""Basic scientific reference citation formatting."""

from .registry import ScientificReference


def format_citation(reference: ScientificReference) -> str:
    """Generate a basic human-readable scientific citation.

    This is a generic format, not a certified APA or IEEE style.
    """

    if not isinstance(reference, ScientificReference):
        raise TypeError("Expected a ScientificReference.")

    year = str(reference.year) if reference.year is not None else "n.d."

    citation = f"{reference.authors} ({year}). {reference.title.rstrip('.')}."

    if reference.publisher:
        citation += f" {reference.publisher.rstrip('.')}."

    if reference.doi:
        citation += f" https://doi.org/{reference.doi}"

    elif reference.url:
        citation += f" {reference.url}"

    return citation

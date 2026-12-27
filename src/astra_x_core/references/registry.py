"""Scientific reference registration and retrieval."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import urlparse

REFERENCE_TYPES = (
    "journal",
    "book",
    "dataset",
    "official_publication",
    "technical_documentation",
    "website",
    "other",
)


@dataclass(frozen=True)
class ScientificReference:
    """Metadata describing a scientific reference."""

    reference_id: str
    title: str
    authors: str
    year: int | None = None
    reference_type: str = "other"
    publisher: str = ""
    doi: str = ""
    url: str = ""
    notes: str = ""

    def __post_init__(self):
        text_fields = (
            "reference_id",
            "title",
            "authors",
            "reference_type",
            "publisher",
            "doi",
            "url",
            "notes",
        )

        for name in text_fields:
            value = getattr(self, name)

            if not isinstance(value, str):
                raise TypeError(f"{name} must be a string.")

            object.__setattr__(self, name, value.strip())

        for name in ("reference_id", "title", "authors"):
            if not getattr(self, name):
                raise ValueError(f"{name} must not be empty.")

        if self.year is not None:
            if isinstance(self.year, bool) or not isinstance(self.year, int):
                raise TypeError("Year must be an integer or None.")

            if not 1 <= self.year <= 9999:
                raise ValueError("Invalid publication year.")

        if self.reference_type not in REFERENCE_TYPES:
            raise ValueError("Unsupported reference type.")

        if self.url:
            parsed = urlparse(self.url)

            if parsed.scheme not in ("http", "https") or not parsed.hostname:
                raise ValueError("URL must be a valid HTTP or HTTPS URL.")

        if self.doi:
            prefix, separator, suffix = self.doi.partition("/")

            if not (
                prefix.startswith("10.")
                and separator
                and suffix
                and not any(c.isspace() for c in self.doi)
            ):
                raise ValueError("Invalid DOI format.")

    def to_dict(self) -> dict:
        """Return reference metadata as a dictionary."""
        return asdict(self)


class ReferenceRegistry:
    """In-memory collection of scientific references."""

    def __init__(self):
        self._references = {}

    def __len__(self) -> int:
        return len(self._references)

    def add(self, reference: ScientificReference) -> None:
        """Register a reference with a unique identifier."""

        if not isinstance(reference, ScientificReference):
            raise TypeError("Expected a ScientificReference.")

        if reference.reference_id in self._references:
            raise ValueError(f"Duplicate reference ID: {reference.reference_id}")

        self._references[reference.reference_id] = reference

    def get(self, reference_id: str) -> ScientificReference:
        """Retrieve a reference by identifier."""

        if reference_id not in self._references:
            raise KeyError(f"Reference not found: {reference_id}")

        return self._references[reference_id]

    def remove(self, reference_id: str) -> ScientificReference:
        """Remove and return a registered reference."""

        reference = self.get(reference_id)
        del self._references[reference_id]

        return reference

    def list_all(self) -> list[ScientificReference]:
        """Return all registered references."""

        return list(self._references.values())

    def search(self, query: str) -> list[ScientificReference]:
        """Search reference metadata without case sensitivity."""

        if not isinstance(query, str):
            raise TypeError("Search query must be a string.")

        query = query.strip().casefold()

        if not query:
            raise ValueError("Search query must not be empty.")

        results = []

        for reference in self.list_all():
            searchable = " ".join(
                str(value)
                for value in reference.to_dict().values()
                if value is not None
            ).casefold()

            if query in searchable:
                results.append(reference)

        return results

    def filter_by_type(
        self,
        reference_type: str,
    ) -> list[ScientificReference]:
        """Retrieve references of a specified type."""

        if reference_type not in REFERENCE_TYPES:
            raise ValueError("Unsupported reference type.")

        return [
            reference
            for reference in self.list_all()
            if reference.reference_type == reference_type
        ]

    def summary(self) -> dict:
        """Summarize registered scientific references."""

        categories = {name: 0 for name in REFERENCE_TYPES}

        for reference in self.list_all():
            categories[reference.reference_type] += 1

        return {
            "total_references": len(self),
            "references_with_doi": sum(bool(r.doi) for r in self.list_all()),
            "references_with_url": sum(bool(r.url) for r in self.list_all()),
            "categories": categories,
        }

    def export_json(self, path: str | Path) -> None:
        """Export reference metadata to a JSON file."""

        data = [reference.to_dict() for reference in self.list_all()]

        Path(path).write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    @classmethod
    def from_json(cls, path: str | Path):
        """Load a reference registry from JSON."""

        data = json.loads(Path(path).read_text(encoding="utf-8"))

        if not isinstance(data, list):
            raise ValueError("Reference JSON must contain a list.")

        registry = cls()

        for record in data:
            if not isinstance(record, dict):
                raise ValueError("Invalid reference record.")

            registry.add(ScientificReference(**record))

        return registry

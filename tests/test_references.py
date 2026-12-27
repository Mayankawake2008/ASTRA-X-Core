"""Check reference metadata validation and local serialization."""

import json

import pytest

from astra_x_core.references import (
    ReferenceRegistry,
    ScientificReference,
    format_citation,
)


def test_reference_metadata_and_citation():
    reference = ScientificReference(
        " R1 ",
        "Example title.",
        " Example authors ",
        2020,
        "dataset",
        publisher="Example publisher.",
        doi="10.1234/example",
        url="https://example.invalid/reference",
    )
    assert reference.reference_id == "R1"
    assert reference.authors == "Example authors"
    assert reference.to_dict()["year"] == 2020
    assert format_citation(reference) == (
        "Example authors (2020). Example title. Example publisher. "
        "https://doi.org/10.1234/example"
    )
    reference = ScientificReference(
        "R2", "Dataset", "Author", url="https://example.invalid"
    )
    assert (
        format_citation(reference) == "Author (n.d.). Dataset. https://example.invalid"
    )
    with pytest.raises(TypeError):
        format_citation({})


@pytest.mark.parametrize(
    ("field", "value", "error"),
    [
        ("title", "", ValueError),
        ("reference_id", " ", ValueError),
        ("authors", 10, TypeError),
        ("year", True, TypeError),
        ("year", 0, ValueError),
        ("reference_type", "unknown", ValueError),
        ("url", "file:///tmp/example", ValueError),
        ("doi", "invalid", ValueError),
        ("doi", "10.1234/with space", ValueError),
    ],
)
def test_invalid_reference(field, value, error):
    args = {"reference_id": "R1", "title": "Example", "authors": "Author"}
    args[field] = value
    with pytest.raises(error):
        ScientificReference(**args)


def test_registry_operations_and_summary(tmp_path):
    registry = ReferenceRegistry()
    first = ScientificReference(
        "R1", "Stellar data", "Author", 2020, "dataset", doi="10.1234/example"
    )
    second = ScientificReference(
        "R2", "Statistics", "Author", url="https://example.invalid"
    )
    registry.add(first)
    registry.add(second)
    assert len(registry) == 2
    assert registry.get("R1") == first
    assert registry.list_all() == [first, second]
    assert registry.search(" sTeLLar ") == [first]
    assert registry.search("not found") == []
    assert registry.filter_by_type("dataset") == [first]
    summary = registry.summary()
    assert summary["total_references"] == 2
    assert summary["references_with_doi"] == 1
    assert summary["references_with_url"] == 1
    assert summary["categories"]["dataset"] == 1
    assert sum(summary["categories"].values()) == 2
    file = tmp_path / "references.json"
    registry.export_json(file)
    loaded = ReferenceRegistry.from_json(file)
    assert loaded.list_all() == registry.list_all()
    assert registry.remove("R1") == first
    assert len(registry) == 1
    assert len(loaded) == 2


def test_registry_rejects_invalid_operations():
    registry = ReferenceRegistry()
    reference = ScientificReference("R1", "Example", "Author")
    registry.add(reference)
    with pytest.raises(ValueError, match="Duplicate"):
        registry.add(reference)
    with pytest.raises(TypeError):
        registry.add({})
    with pytest.raises(KeyError):
        registry.get("missing")
    with pytest.raises(TypeError):
        registry.search(42)
    with pytest.raises(ValueError):
        registry.search(" ")
    with pytest.raises(ValueError):
        registry.filter_by_type("unknown")


@pytest.mark.parametrize("data", [{}, [42], ["record"]])
def test_invalid_reference_json(tmp_path, data):
    file = tmp_path / "invalid.json"
    file.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        ReferenceRegistry.from_json(file)

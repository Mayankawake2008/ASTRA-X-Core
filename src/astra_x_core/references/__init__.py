"""Scientific reference management and citation formatting."""

from .citation import format_citation
from .registry import (
    REFERENCE_TYPES,
    ReferenceRegistry,
    ScientificReference,
)

__all__ = [
    "REFERENCE_TYPES",
    "ReferenceRegistry",
    "ScientificReference",
    "format_citation",
]

"""
Sheaf cohomology for semantic analysis of dependency graphs.

This module implements C⁴ (Crystalline Cohomology for Code Comprehension),
which analyzes the consistency of semantic information across the dependency graph.
"""

from .semantic_sheaf import SemanticSheaf, SheafSection
from .embeddings import SemanticEmbedding
from .cohomology import SheafCohomology
from .conflicts import SemanticConflict, ConflictAnalyzer

__all__ = [
    "SemanticSheaf",
    "SheafSection",
    "SemanticEmbedding",
    "SheafCohomology",
    "SemanticConflict",
    "ConflictAnalyzer"
]

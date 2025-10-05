"""
Topological analysis of dependency graphs.

This module implements TReMA (Topological Refinement of Mathlib Abstraction)
using persistent homology to detect structural complexity in mathematical libraries.
"""

from .filtration import GraphFiltration
from .homology import PersistentHomology
from .features import TopologicalFeatures

__all__ = ["GraphFiltration", "PersistentHomology", "TopologicalFeatures"]

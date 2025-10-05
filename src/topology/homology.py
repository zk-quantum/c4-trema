"""
Persistent homology computation for dependency graphs.

Computes H0, H1, H2 homology groups across graph filtrations
to detect structural features like connected components, loops, and voids.
"""

from __future__ import annotations
import networkx as nx
import numpy as np
from typing import List, Tuple, Dict, Optional, TYPE_CHECKING
from dataclasses import dataclass

# Gudhi will be imported conditionally
if TYPE_CHECKING:
    import gudhi

try:
    import gudhi
    GUDHI_AVAILABLE = True
except ImportError:
    GUDHI_AVAILABLE = False
    print("Warning: Gudhi not installed. Install with: pip install gudhi")


@dataclass
class PersistenceInterval:
    """
    A persistence interval (birth, death) representing a topological feature.

    Attributes:
        dimension: Homology dimension (0, 1, or 2)
        birth: Birth time in filtration
        death: Death time in filtration (inf for features that never die)
        persistence: death - birth (how long the feature persists)
    """
    dimension: int
    birth: float
    death: float

    @property
    def persistence(self) -> float:
        """Compute persistence (lifetime of feature)."""
        if np.isinf(self.death):
            return float('inf')
        return self.death - self.birth

    @property
    def is_infinite(self) -> bool:
        """Check if this is an infinite interval (never dies)."""
        return np.isinf(self.death)


@dataclass
class PersistenceDiagram:
    """
    Complete persistence diagram for all dimensions.

    Attributes:
        intervals: List of all persistence intervals
        h0_intervals: Connected component features (H0)
        h1_intervals: Loop features (H1)
        h2_intervals: Void features (H2)
    """
    intervals: List[PersistenceInterval]

    @property
    def h0_intervals(self) -> List[PersistenceInterval]:
        """Get H0 (connected components) intervals."""
        return [i for i in self.intervals if i.dimension == 0]

    @property
    def h1_intervals(self) -> List[PersistenceInterval]:
        """Get H1 (loops/cycles) intervals."""
        return [i for i in self.intervals if i.dimension == 1]

    @property
    def h2_intervals(self) -> List[PersistenceInterval]:
        """Get H2 (voids) intervals."""
        return [i for i in self.intervals if i.dimension == 2]

    def significant_features(self, dimension: int,
                            persistence_threshold: float = 0.1) -> List[PersistenceInterval]:
        """
        Get significant features (high persistence) in given dimension.

        Args:
            dimension: Homology dimension (0, 1, or 2)
            persistence_threshold: Minimum persistence to consider significant

        Returns:
            List of significant intervals
        """
        intervals = {
            0: self.h0_intervals,
            1: self.h1_intervals,
            2: self.h2_intervals
        }[dimension]

        return [i for i in intervals
                if i.persistence > persistence_threshold or i.is_infinite]


class PersistentHomology:
    """
    Compute persistent homology of dependency graphs.

    Uses Gudhi library for topological data analysis.
    """

    def __init__(self):
        """Initialize persistent homology computer."""
        if not GUDHI_AVAILABLE:
            raise ImportError("Gudhi required. Install with: pip install gudhi")

    def graph_to_simplicial_complex(self, graph: nx.DiGraph,
                                    filtration_values: Dict[str, float]) -> 'gudhi.SimplexTree':
        """
        Convert directed graph to simplicial complex with filtration.

        Strategy:
        1. Nodes -> 0-simplices (vertices)
        2. Edges -> 1-simplices (edges)
        3. Triangles -> 2-simplices (for detecting H2)

        Args:
            graph: Dependency graph
            filtration_values: Filtration value for each node

        Returns:
            Gudhi SimplexTree with filtration
        """
        simplex_tree = gudhi.SimplexTree()

        # Add vertices (0-simplices)
        for node in graph.nodes():
            filt_val = filtration_values.get(node, 0.0)
            simplex_tree.insert([hash(node) % (2**31)], filtration=filt_val)

        # Add edges (1-simplices)
        # For directed graphs, we treat as undirected for homology
        for u, v in graph.edges():
            u_hash = hash(u) % (2**31)
            v_hash = hash(v) % (2**31)
            # Filtration of edge is max of endpoint filtrations
            filt_val = max(filtration_values.get(u, 0.0),
                          filtration_values.get(v, 0.0))
            simplex_tree.insert([u_hash, v_hash], filtration=filt_val)

        # Add triangles (2-simplices) for H2 detection
        # Find all triangles in the undirected version
        undirected = graph.to_undirected()
        triangles = [clique for clique in nx.enumerate_all_cliques(undirected)
                    if len(clique) == 3]

        for triangle in triangles:
            triangle_hashes = [hash(node) % (2**31) for node in triangle]
            filt_val = max(filtration_values.get(node, 0.0) for node in triangle)
            simplex_tree.insert(triangle_hashes, filtration=filt_val)

        return simplex_tree

    def compute_persistence(self, graph: nx.DiGraph,
                           filtration_values: Dict[str, float],
                           max_dimension: int = 2) -> PersistenceDiagram:
        """
        Compute persistent homology.

        Args:
            graph: Dependency graph
            filtration_values: Filtration value for each node
            max_dimension: Maximum homology dimension to compute

        Returns:
            Persistence diagram
        """
        # Convert to simplicial complex
        simplex_tree = self.graph_to_simplicial_complex(graph, filtration_values)

        # Compute persistence
        simplex_tree.compute_persistence()

        # Extract persistence pairs
        persistence_pairs = simplex_tree.persistence()

        # Convert to our dataclass format
        intervals = []
        for dim, (birth, death) in persistence_pairs:
            if dim <= max_dimension:
                intervals.append(PersistenceInterval(
                    dimension=dim,
                    birth=float(birth),
                    death=float(death)
                ))

        return PersistenceDiagram(intervals=intervals)

    def compute_betti_numbers(self, diagram: PersistenceDiagram,
                              threshold: float) -> Dict[int, int]:
        """
        Compute Betti numbers at given filtration threshold.

        Betti numbers count topological features:
        - β0 = number of connected components
        - β1 = number of loops/cycles
        - β2 = number of voids

        Args:
            diagram: Persistence diagram
            threshold: Filtration value

        Returns:
            Dictionary mapping dimension -> Betti number
        """
        betti = {0: 0, 1: 0, 2: 0}

        for interval in diagram.intervals:
            if interval.birth <= threshold < interval.death:
                betti[interval.dimension] += 1

        return betti


class SimplifiedHomology:
    """
    Simplified homology computation without Gudhi.

    Uses basic graph algorithms to detect:
    - H0: Connected components
    - H1: Cycles (simplified - just detects presence)
    - H2: Not computed (requires complex topology)
    """

    def compute_h0(self, graph: nx.DiGraph) -> int:
        """
        Compute H0 (connected components).

        Args:
            graph: Dependency graph

        Returns:
            Number of weakly connected components (β0)
        """
        return nx.number_weakly_connected_components(graph)

    def compute_h1_approximate(self, graph: nx.DiGraph) -> List[List[str]]:
        """
        Approximate H1 by finding simple cycles.

        This is a simplified version - true H1 requires
        computing the cycle space of the graph.

        Args:
            graph: Dependency graph

        Returns:
            List of cycles found
        """
        try:
            cycles = list(nx.simple_cycles(graph))
            return cycles
        except:
            return []

    def detect_structural_features(self, graph: nx.DiGraph) -> Dict:
        """
        Detect basic structural features without full persistent homology.

        Args:
            graph: Dependency graph

        Returns:
            Dictionary of features
        """
        features = {}

        # H0: Connected components
        features['num_components'] = self.compute_h0(graph)

        # H1: Cycles
        cycles = self.compute_h1_approximate(graph)
        features['num_cycles'] = len(cycles)
        features['cycles'] = cycles[:10]  # Store first 10

        # Additional graph features
        features['is_dag'] = nx.is_directed_acyclic_graph(graph)
        features['num_nodes'] = graph.number_of_nodes()
        features['num_edges'] = graph.number_of_edges()

        # Strongly connected components (tighter than H0)
        features['num_strong_components'] = nx.number_strongly_connected_components(graph)

        return features


if __name__ == "__main__":
    print("PersistentHomology module loaded")
    if GUDHI_AVAILABLE:
        print("Gudhi available - full persistent homology enabled")
    else:
        print("Gudhi not available - using simplified homology")
        print("Install with: pip install gudhi")

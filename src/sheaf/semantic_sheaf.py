"""
Semantic sheaf construction on dependency graphs.

A sheaf attaches semantic data to each node and defines how this data
transforms along edges (restriction maps).
"""

import networkx as nx
import numpy as np
from typing import Dict, List, Optional, Callable, Tuple
from dataclasses import dataclass

from .embeddings import SemanticVector, SemanticEmbedding


@dataclass
class SheafSection:
    """
    A section of the sheaf - an assignment of data to nodes.

    In our case, this is a consistent assignment of semantic vectors
    across the graph that respects restriction maps.

    Attributes:
        data: Dictionary mapping nodes to semantic vectors
        is_global: Whether this is a global section (defined everywhere)
    """
    data: Dict[str, SemanticVector]
    is_global: bool = False

    def restrict_to(self, nodes: List[str]) -> 'SheafSection':
        """
        Restrict section to a subset of nodes.

        Args:
            nodes: Nodes to restrict to

        Returns:
            Restricted section
        """
        restricted_data = {
            node: self.data[node]
            for node in nodes
            if node in self.data
        }
        return SheafSection(data=restricted_data, is_global=False)

    def is_compatible(self, edge: Tuple[str, str],
                     restriction_map: Callable) -> bool:
        """
        Check if section is compatible with restriction map along edge.

        Args:
            edge: Edge (source, target)
            restriction_map: Function transforming data along edge

        Returns:
            True if compatible
        """
        source, target = edge

        if source not in self.data or target not in self.data:
            return True  # Vacuously true if not defined

        # Apply restriction map to source data
        restricted = restriction_map(self.data[source])

        # Check if it matches target data
        similarity = restricted.similarity(self.data[target])

        # Compatible if very similar (threshold: 0.8)
        return similarity > 0.8


class SemanticSheaf:
    """
    A sheaf of semantic data on a dependency graph.

    The sheaf consists of:
    1. Stalks: Semantic vector at each node
    2. Restriction maps: How semantics transform along dependencies
    """

    def __init__(self, graph: nx.DiGraph,
                 embeddings: Dict[str, SemanticVector]):
        """
        Initialize semantic sheaf.

        Args:
            graph: Dependency graph
            embeddings: Semantic embeddings for each node
        """
        self.graph = graph
        self.embeddings = embeddings

    def restriction_map(self, edge: Tuple[str, str]) -> Callable:
        """
        Get restriction map for an edge.

        The restriction map describes how semantic meaning transforms
        when a definition uses another definition.

        For now, we use a simple model: semantic vectors combine
        via weighted average.

        Args:
            edge: Edge (source, target) where source is used by target

        Returns:
            Function transforming SemanticVector
        """
        source, target = edge

        def restrict(vec: SemanticVector) -> SemanticVector:
            """
            Transform semantic vector along dependency edge.

            Model: When target uses source, the semantics blend.
            """
            if target not in self.embeddings:
                return vec

            target_vec = self.embeddings[target]

            # Combine vectors (80% source, 20% target context)
            combined_vector = 0.8 * vec.vector + 0.2 * target_vec.vector
            combined_vector = combined_vector / (np.linalg.norm(combined_vector) + 1e-10)

            # Union of concepts
            combined_concepts = vec.concepts | target_vec.concepts

            # Union of axioms
            combined_axioms = vec.axioms | target_vec.axioms

            # Merge metadata
            combined_metadata = {**vec.metadata, **target_vec.metadata}

            return SemanticVector(
                vector=combined_vector,
                concepts=combined_concepts,
                axioms=combined_axioms,
                metadata=combined_metadata
            )

        return restrict

    def global_sections(self) -> List[SheafSection]:
        """
        Compute global sections of the sheaf.

        A global section is a consistent assignment of semantic data
        to all nodes that respects all restriction maps.

        Returns:
            List of global sections
        """
        # The trivial global section: use the embeddings directly
        trivial_section = SheafSection(
            data=self.embeddings.copy(),
            is_global=True
        )

        # For now, return just the trivial section
        # Computing all global sections is computationally intensive
        return [trivial_section]

    def compute_obstruction(self, node_set: List[str]) -> Optional[np.ndarray]:
        """
        Compute obstruction to extending a local section.

        This is the key to H^1 computation: if we can define
        a section on each edge but can't glue them together,
        there's an obstruction.

        Args:
            node_set: Set of nodes to analyze

        Returns:
            Obstruction cocycle (or None if no obstruction)
        """
        # Create subgraph
        subgraph = self.graph.subgraph(node_set)

        # For each edge, compute how much the restriction map
        # differs from the identity
        obstructions = {}

        for edge in subgraph.edges():
            source, target = edge

            if source not in self.embeddings or target not in self.embeddings:
                continue

            # Apply restriction map
            source_vec = self.embeddings[source]
            restricted = self.restriction_map(edge)(source_vec)

            # Compare with actual target embedding
            target_vec = self.embeddings[target]

            # Obstruction is the difference
            obstruction = restricted.vector - target_vec.vector
            obstructions[edge] = np.linalg.norm(obstruction)

        if not obstructions:
            return None

        # Return as array for cohomology computation
        return np.array(list(obstructions.values()))

    def analyze_consistency(self) -> Dict:
        """
        Analyze semantic consistency across the graph.

        Returns:
            Dictionary of consistency metrics
        """
        analysis = {
            'num_nodes': len(self.embeddings),
            'num_edges': self.graph.number_of_edges(),
            'global_sections': len(self.global_sections()),
            'consistency_scores': []
        }

        # Check consistency along each edge
        for edge in self.graph.edges():
            source, target = edge

            if source not in self.embeddings or target not in self.embeddings:
                continue

            # Check if embeddings are compatible along this edge
            source_vec = self.embeddings[source]
            target_vec = self.embeddings[target]

            # Apply restriction and measure discrepancy
            restricted = self.restriction_map(edge)(source_vec)
            similarity = restricted.similarity(target_vec)

            analysis['consistency_scores'].append({
                'edge': edge,
                'similarity': similarity,
                'is_consistent': similarity > 0.8
            })

        # Compute statistics
        if analysis['consistency_scores']:
            sims = [s['similarity'] for s in analysis['consistency_scores']]
            analysis['mean_consistency'] = np.mean(sims)
            analysis['min_consistency'] = np.min(sims)
            analysis['num_inconsistent'] = sum(
                1 for s in analysis['consistency_scores']
                if not s['is_consistent']
            )
        else:
            analysis['mean_consistency'] = 1.0
            analysis['min_consistency'] = 1.0
            analysis['num_inconsistent'] = 0

        return analysis


def build_semantic_sheaf(graph: nx.DiGraph,
                        embedding_dim: int = 128) -> SemanticSheaf:
    """
    Build semantic sheaf for a dependency graph.

    Args:
        graph: Dependency graph
        embedding_dim: Dimension of embedding vectors

    Returns:
        Semantic sheaf
    """
    # Extract embeddings
    embedder = SemanticEmbedding(embedding_dim=embedding_dim)
    embeddings = embedder.embed_graph(graph)

    # Build sheaf
    sheaf = SemanticSheaf(graph, embeddings)

    return sheaf


if __name__ == "__main__":
    print("SemanticSheaf module loaded")

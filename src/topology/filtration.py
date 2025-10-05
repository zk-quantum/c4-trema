"""
Graph filtration strategies for persistent homology.

A filtration is a nested sequence of subgraphs:
    G_0 ⊆ G_1 ⊆ G_2 ⊆ ... ⊆ G_n = G

Different filtration strategies reveal different structural properties.
"""

import networkx as nx
import numpy as np
from typing import List, Tuple, Callable, Dict, Optional
from dataclasses import dataclass


@dataclass
class Filtration:
    """
    A filtration on a graph.

    Attributes:
        values: Filtration value for each node/edge
        ordering: Nodes/edges sorted by filtration value
        max_value: Maximum filtration value
    """
    values: Dict[str, float]
    ordering: List[Tuple[str, float]]
    max_value: float

    def get_subgraph_at(self, graph: nx.DiGraph, threshold: float) -> nx.DiGraph:
        """
        Get subgraph containing all nodes/edges with filtration value <= threshold.

        Args:
            graph: The original graph
            threshold: Filtration threshold

        Returns:
            Subgraph at this filtration value
        """
        nodes = [node for node, val in self.values.items() if val <= threshold]
        return graph.subgraph(nodes).copy()


class GraphFiltration:
    """
    Compute filtrations on dependency graphs.

    Multiple filtration strategies to reveal different structural properties.
    """

    def __init__(self, graph: nx.DiGraph):
        """
        Initialize filtration computer.

        Args:
            graph: Dependency graph to filter
        """
        self.graph = graph

    def degree_filtration(self, mode: str = 'total') -> Filtration:
        """
        Filtration based on node degree.

        Low-degree nodes appear first (simple dependencies),
        high-degree nodes appear later (hub nodes).

        Args:
            mode: 'in', 'out', or 'total' degree

        Returns:
            Degree-based filtration
        """
        values = {}

        for node in self.graph.nodes():
            if mode == 'in':
                deg = self.graph.in_degree(node)
            elif mode == 'out':
                deg = self.graph.out_degree(node)
            else:  # total
                deg = self.graph.in_degree(node) + self.graph.out_degree(node)

            values[node] = float(deg)

        ordering = sorted(values.items(), key=lambda x: x[1])
        max_value = max(values.values()) if values else 0.0

        return Filtration(values=values, ordering=ordering, max_value=max_value)

    def depth_filtration(self) -> Filtration:
        """
        Filtration based on graph depth (topological ordering).

        Nodes with no dependencies appear first (axioms),
        nodes that depend on many levels appear later.

        Returns:
            Depth-based filtration
        """
        values = {}

        # Compute depths using longest path from sources
        # For DAGs, this is the topological level
        try:
            # Find source nodes (no predecessors)
            sources = [n for n in self.graph.nodes() if self.graph.in_degree(n) == 0]

            # BFS to compute depths
            depths = {node: float('inf') for node in self.graph.nodes()}
            for source in sources:
                depths[source] = 0.0

            # Use topological sort if DAG
            if nx.is_directed_acyclic_graph(self.graph):
                for node in nx.topological_sort(self.graph):
                    if depths[node] == float('inf'):
                        depths[node] = 0.0
                    for successor in self.graph.successors(node):
                        depths[successor] = min(depths[successor], depths[node] + 1)
            else:
                # For non-DAGs, use shortest path lengths
                for source in sources:
                    lengths = nx.single_source_shortest_path_length(self.graph, source)
                    for node, length in lengths.items():
                        depths[node] = min(depths[node], float(length))

            # Replace any remaining infinities with max + 1
            max_finite = max((d for d in depths.values() if d != float('inf')), default=0)
            values = {k: (v if v != float('inf') else max_finite + 1) for k, v in depths.items()}

        except Exception as e:
            print(f"Warning: Depth filtration failed ({e}), using degree filtration")
            return self.degree_filtration()

        ordering = sorted(values.items(), key=lambda x: x[1])
        max_value = max(values.values()) if values else 0.0

        return Filtration(values=values, ordering=ordering, max_value=max_value)

    def betweenness_filtration(self) -> Filtration:
        """
        Filtration based on betweenness centrality.

        Peripheral nodes appear first,
        important "bridge" nodes appear later.

        Returns:
            Betweenness-based filtration
        """
        betweenness = nx.betweenness_centrality(self.graph)

        ordering = sorted(betweenness.items(), key=lambda x: x[1])
        max_value = max(betweenness.values()) if betweenness else 0.0

        return Filtration(values=betweenness, ordering=ordering, max_value=max_value)

    def pagerank_filtration(self) -> Filtration:
        """
        Filtration based on PageRank.

        Low-importance nodes appear first,
        highly-referenced theorems appear later.

        Returns:
            PageRank-based filtration
        """
        try:
            pagerank = nx.pagerank(self.graph)
        except:
            # Fallback if PageRank doesn't converge
            pagerank = {node: 1.0 / self.graph.number_of_nodes()
                       for node in self.graph.nodes()}

        ordering = sorted(pagerank.items(), key=lambda x: x[1])
        max_value = max(pagerank.values()) if pagerank else 0.0

        return Filtration(values=pagerank, ordering=ordering, max_value=max_value)

    def custom_filtration(self, value_function: Callable[[str], float]) -> Filtration:
        """
        Create custom filtration using user-defined function.

        Args:
            value_function: Function mapping node name to filtration value

        Returns:
            Custom filtration
        """
        values = {node: value_function(node) for node in self.graph.nodes()}

        ordering = sorted(values.items(), key=lambda x: x[1])
        max_value = max(values.values()) if values else 0.0

        return Filtration(values=values, ordering=ordering, max_value=max_value)

    def get_filtration_sequence(self, filtration: Filtration,
                                num_steps: int = 50) -> List[Tuple[float, nx.DiGraph]]:
        """
        Generate sequence of subgraphs at different filtration values.

        Args:
            filtration: The filtration to use
            num_steps: Number of steps in the sequence

        Returns:
            List of (threshold, subgraph) pairs
        """
        if filtration.max_value == 0:
            return [(0.0, self.graph)]

        thresholds = np.linspace(0, filtration.max_value, num_steps)
        sequence = []

        for t in thresholds:
            subgraph = filtration.get_subgraph_at(self.graph, t)
            sequence.append((t, subgraph))

        return sequence


if __name__ == "__main__":
    # Example usage
    print("GraphFiltration module loaded")
    print("Available filtrations:")
    print("  - degree_filtration()")
    print("  - depth_filtration()")
    print("  - betweenness_filtration()")
    print("  - pagerank_filtration()")
    print("  - custom_filtration(func)")

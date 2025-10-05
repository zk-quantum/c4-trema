"""
Dependency graph construction and analysis.

Builds NetworkX graphs from extracted Lean definitions.
"""

import networkx as nx
from typing import Dict, List, Set, Optional, Tuple
from pathlib import Path
import json
import pickle

from .lean_parser import LeanDefinition


class DependencyGraph:
    """
    Dependency graph for Lean mathematical library.

    Represents theorems/definitions as nodes and dependencies as directed edges.
    """

    def __init__(self):
        """Initialize empty dependency graph."""
        self.graph = nx.DiGraph()
        self.definitions: Dict[str, LeanDefinition] = {}

    def build_from_definitions(self, definitions: Dict[str, LeanDefinition]):
        """
        Build graph from extracted Lean definitions.

        Args:
            definitions: Dictionary of LeanDefinition objects
        """
        self.definitions = definitions

        # Add nodes for all definitions
        for name, defn in definitions.items():
            self.graph.add_node(
                name,
                kind=defn.kind,
                file=defn.file_path,
                line=defn.line_number,
                type_sig=defn.type_signature,
                docstring=defn.docstring
            )

        # Add edges for dependencies
        for name, defn in definitions.items():
            for dep in defn.dependencies:
                # Only add edge if dependency exists in our definitions
                if dep in definitions:
                    self.graph.add_edge(dep, name)  # dep -> name (dep is used by name)

        print(f"Built graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")

    def get_statistics(self) -> Dict:
        """
        Compute basic graph statistics.

        Returns:
            Dictionary of statistics
        """
        stats = {
            "num_nodes": self.graph.number_of_nodes(),
            "num_edges": self.graph.number_of_edges(),
            "num_strongly_connected_components": nx.number_strongly_connected_components(self.graph),
            "num_weakly_connected_components": nx.number_weakly_connected_components(self.graph),
            "is_dag": nx.is_directed_acyclic_graph(self.graph),
        }

        if stats["num_nodes"] > 0:
            # Degree statistics
            in_degrees = [d for n, d in self.graph.in_degree()]
            out_degrees = [d for n, d in self.graph.out_degree()]

            stats["avg_in_degree"] = sum(in_degrees) / len(in_degrees)
            stats["avg_out_degree"] = sum(out_degrees) / len(out_degrees)
            stats["max_in_degree"] = max(in_degrees)
            stats["max_out_degree"] = max(out_degrees)

            # Find most depended-upon definitions
            stats["top_dependencies"] = sorted(
                self.graph.in_degree(),
                key=lambda x: x[1],
                reverse=True
            )[:10]

        # Kind distribution
        kinds = [self.graph.nodes[n].get('kind', 'unknown') for n in self.graph.nodes()]
        stats["kind_distribution"] = {kind: kinds.count(kind) for kind in set(kinds)}

        return stats

    def find_cycles(self) -> List[List[str]]:
        """
        Find all simple cycles in the graph.

        Returns:
            List of cycles (each cycle is a list of node names)
        """
        try:
            cycles = list(nx.simple_cycles(self.graph))
            print(f"Found {len(cycles)} cycles")
            return cycles
        except Exception as e:
            print(f"Error finding cycles: {e}")
            return []

    def get_subgraph(self, node_names: List[str]) -> nx.DiGraph:
        """
        Extract subgraph containing specified nodes and their dependencies.

        Args:
            node_names: List of node names to include

        Returns:
            NetworkX DiGraph subgraph
        """
        # Get all ancestors (dependencies) of the specified nodes
        all_nodes = set(node_names)
        for node in node_names:
            if node in self.graph:
                all_nodes.update(nx.ancestors(self.graph, node))

        return self.graph.subgraph(all_nodes).copy()

    def get_module_subgraph(self, module_prefix: str) -> nx.DiGraph:
        """
        Extract subgraph for a specific module (e.g., 'Algebra', 'Topology').

        Args:
            module_prefix: Module prefix to filter by

        Returns:
            NetworkX DiGraph subgraph
        """
        matching_nodes = [
            n for n in self.graph.nodes()
            if n.startswith(module_prefix)
        ]
        return self.get_subgraph(matching_nodes)

    def save(self, path: Path):
        """
        Save graph to file.

        Args:
            path: Output file path
        """
        # Save as pickle (primary format - preserves all data)
        pickle_path = path.with_suffix('.pickle')
        with open(pickle_path, 'wb') as f:
            pickle.dump({
                'graph': self.graph,
                'definitions': self.definitions
            }, f)
        print(f"Saved graph to {pickle_path}")

        # Try to save as GraphML for interoperability (optional)
        try:
            # Remove None values from node attributes for GraphML compatibility
            graph_copy = self.graph.copy()
            for node in graph_copy.nodes():
                attrs = graph_copy.nodes[node]
                for key in list(attrs.keys()):
                    if attrs[key] is None:
                        del attrs[key]

            graphml_path = path.with_suffix('.graphml')
            nx.write_graphml(graph_copy, graphml_path)
            print(f"Saved GraphML to {graphml_path}")
        except Exception as e:
            print(f"Note: Could not save GraphML format ({e})")

    def load(self, path: Path):
        """
        Load graph from file.

        Args:
            path: Input file path
        """
        # Try pickle first (faster)
        pickle_path = path.with_suffix('.pickle')
        if pickle_path.exists():
            with open(pickle_path, 'rb') as f:
                data = pickle.load(f)
                self.graph = data['graph']
                self.definitions = data['definitions']
            print(f"Loaded graph from {pickle_path}")
        else:
            # Fall back to GraphML
            graphml_path = path.with_suffix('.graphml')
            self.graph = nx.read_graphml(graphml_path, node_type=str)
            print(f"Loaded graph from {graphml_path}")

    def get_neighbors(self, node: str, direction: str = 'both') -> Set[str]:
        """
        Get neighbors of a node.

        Args:
            node: Node name
            direction: 'in' (dependencies), 'out' (dependents), or 'both'

        Returns:
            Set of neighbor node names
        """
        if node not in self.graph:
            return set()

        if direction == 'in':
            return set(self.graph.predecessors(node))
        elif direction == 'out':
            return set(self.graph.successors(node))
        else:
            return set(self.graph.predecessors(node)) | set(self.graph.successors(node))


if __name__ == "__main__":
    # Example usage
    from .lean_parser import LeanParser

    parser = LeanParser()

    # This is a placeholder - actual usage would parse real Mathlib
    print("DependencyGraph module loaded")
    print("Usage: Build graph from LeanParser definitions")

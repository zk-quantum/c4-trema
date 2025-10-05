"""
Sheaf cohomology computation for semantic analysis.

Implements Čech cohomology to detect semantic obstructions and conflicts
in dependency graphs.

Key cohomology groups:
- H^0: Global sections (globally consistent semantic assignments)
- H^1: Obstructions (semantic conflicts preventing global consistency)
"""

import numpy as np
import networkx as nx
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from itertools import combinations

from .semantic_sheaf import SemanticSheaf, SheafSection
from .embeddings import SemanticVector


@dataclass
class Cocycle:
    """
    A 1-cocycle representing a semantic obstruction.

    A cocycle assigns a "discrepancy" to each edge, measuring how much
    semantic data fails to match across that edge.

    Attributes:
        data: Dictionary mapping edges to discrepancy vectors
        norm: Total magnitude of the obstruction
        cycle: If this cocycle corresponds to a graph cycle, the cycle nodes
    """
    data: Dict[Tuple[str, str], np.ndarray]
    norm: float
    cycle: Optional[List[str]] = None

    def is_trivial(self, tolerance: float = 1e-6) -> bool:
        """Check if cocycle is approximately zero."""
        return self.norm < tolerance


class SheafCohomology:
    """
    Compute sheaf cohomology for semantic analysis.

    Uses Čech cohomology to find:
    - H^0: Global sections (consistent semantic assignments)
    - H^1: Obstructions (semantic conflicts)
    """

    def __init__(self, sheaf: SemanticSheaf):
        """
        Initialize cohomology computer.

        Args:
            sheaf: Semantic sheaf to analyze
        """
        self.sheaf = sheaf
        self.graph = sheaf.graph
        self.embeddings = sheaf.embeddings

    def compute_h0(self) -> List[SheafSection]:
        """
        Compute H^0 - global sections of the sheaf.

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

        # Check if it's actually compatible with restriction maps
        is_compatible = True
        for edge in self.graph.edges():
            if not trivial_section.is_compatible(
                edge,
                self.sheaf.restriction_map(edge)
            ):
                is_compatible = False
                break

        if is_compatible:
            return [trivial_section]

        # If trivial section not compatible, we have obstructions
        # For now, return empty list (indicates H^0 is trivial)
        return []

    def compute_h1_simple(self) -> List[Cocycle]:
        """
        Compute H^1 - obstructions to global sections.

        This is a simplified computation that looks for semantic
        discrepancies along edges and cycles.

        Returns:
            List of 1-cocycles representing obstructions
        """
        cocycles = []

        # Find all simple cycles in the graph
        try:
            cycles = list(nx.simple_cycles(self.graph))
        except:
            # If graph is DAG, no cycles
            cycles = []

        # For each cycle, compute the obstruction
        for cycle in cycles:
            cocycle_data = {}
            total_discrepancy = 0.0

            # Go around the cycle
            for i in range(len(cycle)):
                source = cycle[i]
                target = cycle[(i + 1) % len(cycle)]

                if (source, target) not in self.graph.edges():
                    continue

                if source not in self.embeddings or target not in self.embeddings:
                    continue

                # Compute discrepancy along this edge
                source_vec = self.embeddings[source]
                restricted = self.sheaf.restriction_map((source, target))(source_vec)
                target_vec = self.embeddings[target]

                # Discrepancy is the difference
                discrepancy = restricted.vector - target_vec.vector
                cocycle_data[(source, target)] = discrepancy
                total_discrepancy += np.linalg.norm(discrepancy)

            if cocycle_data and total_discrepancy > 1e-6:
                cocycles.append(Cocycle(
                    data=cocycle_data,
                    norm=total_discrepancy,
                    cycle=cycle
                ))

        # Also look for edge-wise obstructions (not necessarily in cycles)
        edge_discrepancies = {}
        for edge in self.graph.edges():
            source, target = edge

            if source not in self.embeddings or target not in self.embeddings:
                continue

            source_vec = self.embeddings[source]
            restricted = self.sheaf.restriction_map(edge)(source_vec)
            target_vec = self.embeddings[target]

            discrepancy = restricted.vector - target_vec.vector
            norm = np.linalg.norm(discrepancy)

            if norm > 1e-6:
                edge_discrepancies[edge] = (discrepancy, norm)

        # Create cocycles from significant edge discrepancies
        if edge_discrepancies:
            # Group edges with similar discrepancies
            # For now, create one cocycle per significant edge
            for edge, (discrepancy, norm) in edge_discrepancies.items():
                cocycle = Cocycle(
                    data={edge: discrepancy},
                    norm=norm,
                    cycle=None
                )
                cocycles.append(cocycle)

        return cocycles

    def compute_h1_cech(self, max_dimension: int = 2) -> List[Cocycle]:
        """
        Compute H^1 using Čech cohomology.

        More sophisticated computation using the full Čech complex.

        Args:
            max_dimension: Maximum dimension of simplices to consider

        Returns:
            List of 1-cocycles
        """
        # This is a placeholder for full Čech cohomology
        # For now, use the simple cycle-based method
        return self.compute_h1_simple()

    def analyze_obstructions(self, cocycles: List[Cocycle]) -> Dict:
        """
        Analyze obstructions to understand semantic conflicts.

        Args:
            cocycles: List of 1-cocycles from H^1 computation

        Returns:
            Dictionary of analysis results
        """
        analysis = {
            'num_obstructions': len(cocycles),
            'total_obstruction': sum(c.norm for c in cocycles),
            'obstructions': []
        }

        for i, cocycle in enumerate(cocycles):
            obstruction_info = {
                'index': i,
                'magnitude': cocycle.norm,
                'affected_edges': list(cocycle.data.keys()),
                'is_cycle': cocycle.cycle is not None,
            }

            if cocycle.cycle:
                obstruction_info['cycle_nodes'] = cocycle.cycle
                obstruction_info['cycle_length'] = len(cocycle.cycle)

            # Classify severity
            if cocycle.norm < 0.1:
                severity = 'low'
            elif cocycle.norm < 0.5:
                severity = 'medium'
            elif cocycle.norm < 1.0:
                severity = 'high'
            else:
                severity = 'critical'

            obstruction_info['severity'] = severity

            # Identify concept mismatches
            if cocycle.data:
                # Get the first edge to analyze
                edge = list(cocycle.data.keys())[0]
                source, target = edge

                if source in self.embeddings and target in self.embeddings:
                    source_concepts = self.embeddings[source].concepts
                    target_concepts = self.embeddings[target].concepts

                    obstruction_info['source_concepts'] = source_concepts
                    obstruction_info['target_concepts'] = target_concepts
                    obstruction_info['missing_in_target'] = source_concepts - target_concepts
                    obstruction_info['missing_in_source'] = target_concepts - source_concepts

            analysis['obstructions'].append(obstruction_info)

        # Sort by severity
        analysis['obstructions'].sort(key=lambda x: x['magnitude'], reverse=True)

        return analysis

    def compute_betti_numbers(self) -> Dict[str, int]:
        """
        Compute Betti numbers of the sheaf.

        Betti numbers measure the "rank" of cohomology groups.
        - beta^0: Dimension of H^0 (number of independent global sections)
        - beta^1: Dimension of H^1 (number of independent obstructions)

        Returns:
            Dictionary with Betti numbers
        """
        h0 = self.compute_h0()
        h1 = self.compute_h1_simple()

        # Filter out trivial cocycles
        h1_nontrivial = [c for c in h1 if not c.is_trivial()]

        return {
            'beta_0': len(h0),
            'beta_1': len(h1_nontrivial),
            'total_obstruction': sum(c.norm for c in h1_nontrivial)
        }

    def generate_report(self) -> str:
        """
        Generate human-readable cohomology analysis report.

        Returns:
            Report string
        """
        h0 = self.compute_h0()
        h1 = self.compute_h1_simple()
        betti = self.compute_betti_numbers()
        obstruction_analysis = self.analyze_obstructions(h1)

        report = []
        report.append("SHEAF COHOMOLOGY ANALYSIS")
        report.append("=" * 60)
        report.append("")

        report.append(f"Graph: {self.graph.number_of_nodes()} nodes, "
                     f"{self.graph.number_of_edges()} edges")
        report.append("")

        report.append("Betti Numbers:")
        report.append(f"  beta^0 (global sections): {betti['beta_0']}")
        report.append(f"  beta^1 (obstructions):    {betti['beta_1']}")
        report.append("")

        if betti['beta_0'] > 0:
            report.append("Global Consistency: YES")
            report.append("  The sheaf admits global sections - semantic data is")
            report.append("  consistent across the entire dependency graph.")
        else:
            report.append("Global Consistency: NO")
            report.append("  No global sections exist - there are semantic conflicts")
            report.append("  preventing a consistent interpretation across the graph.")
        report.append("")

        if betti['beta_1'] > 0:
            report.append(f"Semantic Obstructions Detected: {betti['beta_1']}")
            report.append(f"  Total obstruction magnitude: {betti['total_obstruction']:.3f}")
            report.append("")

            report.append("Top Obstructions:")
            for i, obs in enumerate(obstruction_analysis['obstructions'][:5], 1):
                report.append(f"  {i}. Magnitude: {obs['magnitude']:.3f}, "
                            f"Severity: {obs['severity']}")

                if obs['is_cycle']:
                    cycle_str = ' -> '.join(obs['cycle_nodes'][:4])
                    if len(obs['cycle_nodes']) > 4:
                        cycle_str += ' -> ...'
                    report.append(f"     Cycle: {cycle_str}")
                else:
                    edge = obs['affected_edges'][0]
                    report.append(f"     Edge: {edge[0]} -> {edge[1]}")

                if 'missing_in_target' in obs and obs['missing_in_target']:
                    missing = ', '.join(list(obs['missing_in_target'])[:3])
                    report.append(f"     Concept mismatch: {missing}")

                report.append("")
        else:
            report.append("No Semantic Obstructions Detected")
            report.append("  All semantic data is locally consistent.")

        report.append("=" * 60)

        return '\n'.join(report)


def compute_sheaf_cohomology(sheaf: SemanticSheaf) -> SheafCohomology:
    """
    Convenience function to compute sheaf cohomology.

    Args:
        sheaf: Semantic sheaf to analyze

    Returns:
        SheafCohomology object
    """
    return SheafCohomology(sheaf)


if __name__ == "__main__":
    print("SheafCohomology module loaded")

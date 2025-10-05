"""
Topological feature extraction and interpretation.

Analyzes persistence diagrams to extract meaningful insights
about mathematical library structure.
"""

import networkx as nx
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from .homology import PersistenceDiagram, PersistenceInterval


@dataclass
class TopologicalComplexity:
    """
    Topological complexity metrics for a graph.

    Attributes:
        betti_numbers: Betti numbers at different filtration values
        total_persistence: Sum of all persistence values
        max_persistence: Maximum persistence value
        num_significant_features: Number of highly persistent features
        complexity_score: Overall complexity score (0-1)
    """
    betti_numbers: Dict[str, Dict[int, int]]  # threshold -> dimension -> count
    total_persistence: Dict[int, float]  # dimension -> total
    max_persistence: Dict[int, float]  # dimension -> max
    num_significant_features: Dict[int, int]  # dimension -> count
    complexity_score: float


class TopologicalFeatures:
    """
    Extract and analyze topological features from persistence diagrams.
    """

    def __init__(self):
        """Initialize feature analyzer."""
        pass

    def analyze_persistence_diagram(self, diagram: PersistenceDiagram,
                                    persistence_threshold: float = 0.1) -> Dict:
        """
        Analyze persistence diagram to extract features.

        Args:
            diagram: Persistence diagram to analyze
            persistence_threshold: Threshold for significant features

        Returns:
            Dictionary of features and statistics
        """
        analysis = {}

        # Count features by dimension
        analysis['num_h0_features'] = len(diagram.h0_intervals)
        analysis['num_h1_features'] = len(diagram.h1_intervals)
        analysis['num_h2_features'] = len(diagram.h2_intervals)

        # Significant features (high persistence)
        analysis['significant_h0'] = len(diagram.significant_features(0, persistence_threshold))
        analysis['significant_h1'] = len(diagram.significant_features(1, persistence_threshold))
        analysis['significant_h2'] = len(diagram.significant_features(2, persistence_threshold))

        # Persistence statistics
        for dim, name in [(0, 'h0'), (1, 'h1'), (2, 'h2')]:
            intervals = [i for i in diagram.intervals if i.dimension == dim]
            if intervals:
                finite_intervals = [i for i in intervals if not i.is_infinite]
                if finite_intervals:
                    persistences = [i.persistence for i in finite_intervals]
                    analysis[f'{name}_mean_persistence'] = np.mean(persistences)
                    analysis[f'{name}_max_persistence'] = np.max(persistences)
                    analysis[f'{name}_total_persistence'] = np.sum(persistences)
                else:
                    analysis[f'{name}_mean_persistence'] = 0.0
                    analysis[f'{name}_max_persistence'] = 0.0
                    analysis[f'{name}_total_persistence'] = 0.0

                # Infinite intervals (never die)
                analysis[f'{name}_infinite_features'] = len([i for i in intervals if i.is_infinite])

        return analysis

    def identify_circular_dependencies(self, diagram: PersistenceDiagram,
                                      graph: nx.DiGraph,
                                      min_persistence: float = 0.5) -> List[Dict]:
        """
        Identify circular dependencies from H1 features.

        H1 features represent 1-dimensional holes (loops/cycles).
        High-persistence H1 features indicate important circular dependencies.

        Args:
            diagram: Persistence diagram
            graph: Original dependency graph
            min_persistence: Minimum persistence to report

        Returns:
            List of circular dependency analyses
        """
        circular_deps = []

        significant_h1 = diagram.significant_features(1, min_persistence)

        for i, interval in enumerate(significant_h1):
            analysis = {
                'id': i,
                'birth': interval.birth,
                'death': interval.death,
                'persistence': interval.persistence,
                'is_infinite': interval.is_infinite,
                'severity': self._assess_loop_severity(interval),
            }

            circular_deps.append(analysis)

        return circular_deps

    def _assess_loop_severity(self, interval: PersistenceInterval) -> str:
        """
        Assess severity of a circular dependency.

        Args:
            interval: H1 persistence interval

        Returns:
            Severity level: 'low', 'medium', 'high', 'critical'
        """
        if interval.is_infinite:
            return 'critical'  # Never resolves
        elif interval.persistence > 2.0:
            return 'high'
        elif interval.persistence > 1.0:
            return 'medium'
        else:
            return 'low'

    def identify_abstraction_quality(self, diagram: PersistenceDiagram) -> Dict:
        """
        Assess abstraction quality from H2 features.

        H2 features represent 2-dimensional voids.
        High H2 can indicate good layered abstractions
        (voids between abstraction layers).

        Args:
            diagram: Persistence diagram

        Returns:
            Quality assessment
        """
        h2_features = diagram.h2_intervals

        assessment = {
            'num_voids': len(h2_features),
            'quality_score': 0.0,
            'interpretation': ''
        }

        if not h2_features:
            assessment['interpretation'] = 'Flat structure - limited abstraction layering'
            assessment['quality_score'] = 0.3
        elif len(h2_features) < 3:
            assessment['interpretation'] = 'Moderate abstraction - some layering present'
            assessment['quality_score'] = 0.6
        else:
            # Many voids can indicate rich abstraction hierarchy
            assessment['interpretation'] = 'Rich abstraction - well-layered structure'
            assessment['quality_score'] = 0.9

        return assessment

    def compute_complexity_score(self, diagram: PersistenceDiagram,
                                 graph: nx.DiGraph) -> TopologicalComplexity:
        """
        Compute overall topological complexity.

        Combines multiple metrics into a complexity score.

        Args:
            diagram: Persistence diagram
            graph: Dependency graph

        Returns:
            Complexity metrics
        """
        # Compute Betti numbers at different thresholds
        betti_numbers = {}
        max_filt = max([i.death for i in diagram.intervals if not i.is_infinite],
                      default=1.0)

        for t in np.linspace(0, max_filt, 10):
            from .homology import PersistentHomology
            ph = PersistentHomology() if diagram.intervals else None
            if ph:
                try:
                    betti = ph.compute_betti_numbers(diagram, t)
                    betti_numbers[f'{t:.2f}'] = betti
                except:
                    pass

        # Persistence totals
        total_persistence = {}
        max_persistence = {}
        for dim in [0, 1, 2]:
            intervals = [i for i in diagram.intervals
                        if i.dimension == dim and not i.is_infinite]
            if intervals:
                total_persistence[dim] = sum(i.persistence for i in intervals)
                max_persistence[dim] = max(i.persistence for i in intervals)
            else:
                total_persistence[dim] = 0.0
                max_persistence[dim] = 0.0

        # Count significant features
        num_significant = {}
        for dim in [0, 1, 2]:
            num_significant[dim] = len(diagram.significant_features(dim, 0.5))

        # Compute complexity score
        # Higher H1 = more loops = higher complexity (bad)
        # Higher H2 = more structure = moderate complexity (could be good)
        h1_complexity = min(1.0, len(diagram.h1_intervals) / 10.0)
        h2_complexity = min(0.5, len(diagram.h2_intervals) / 10.0)

        complexity_score = h1_complexity + h2_complexity

        return TopologicalComplexity(
            betti_numbers=betti_numbers,
            total_persistence=total_persistence,
            max_persistence=max_persistence,
            num_significant_features=num_significant,
            complexity_score=complexity_score
        )

    def generate_report(self, diagram: PersistenceDiagram,
                       graph: nx.DiGraph) -> str:
        """
        Generate human-readable analysis report.

        Args:
            diagram: Persistence diagram
            graph: Dependency graph

        Returns:
            Formatted report string
        """
        report = []
        report.append("=" * 60)
        report.append("TOPOLOGICAL ANALYSIS REPORT")
        report.append("=" * 60)

        # Basic statistics
        analysis = self.analyze_persistence_diagram(diagram)
        report.append("\nFeature Counts:")
        report.append(f"  H0 (Connected Components): {analysis['num_h0_features']}")
        report.append(f"  H1 (Loops/Cycles):          {analysis['num_h1_features']}")
        report.append(f"  H2 (Voids):                 {analysis['num_h2_features']}")

        report.append("\nSignificant Features (high persistence):")
        report.append(f"  H0: {analysis['significant_h0']}")
        report.append(f"  H1: {analysis['significant_h1']}")
        report.append(f"  H2: {analysis['significant_h2']}")

        # Circular dependencies
        circular = self.identify_circular_dependencies(diagram, graph)
        if circular:
            report.append("\nCircular Dependencies Detected:")
            for dep in circular[:5]:  # Show top 5
                report.append(f"  - Persistence: {dep['persistence']:.2f}, "
                            f"Severity: {dep['severity']}")

        # Abstraction quality
        abstraction = self.identify_abstraction_quality(diagram)
        report.append(f"\nAbstraction Quality:")
        report.append(f"  Score: {abstraction['quality_score']:.2f}")
        report.append(f"  {abstraction['interpretation']}")

        # Complexity
        complexity = self.compute_complexity_score(diagram, graph)
        report.append(f"\nOverall Complexity Score: {complexity.complexity_score:.2f}")

        report.append("=" * 60)

        return "\n".join(report)


if __name__ == "__main__":
    print("TopologicalFeatures module loaded")

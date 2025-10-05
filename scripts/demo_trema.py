#!/usr/bin/env python3
"""
TReMA Demo: Topological Refinement of Mathlib Abstraction

Demonstrates persistent homology analysis of dependency graphs.

This script:
1. Loads a dependency graph
2. Computes filtrations
3. Analyzes topological features
4. Generates reports

Works with or without Gudhi (uses simplified analysis as fallback).
"""

import sys
from pathlib import Path
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from graph_extraction.dependency_graph import DependencyGraph
from topology.filtration import GraphFiltration
from topology.homology import SimplifiedHomology, GUDHI_AVAILABLE
from topology.features import TopologicalFeatures

if GUDHI_AVAILABLE:
    from topology.homology import PersistentHomology


def print_section(title):
    """Print section header."""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def analyze_with_simplified_homology(graph_obj, filtration_obj):
    """Analyze using simplified homology (no Gudhi required)."""
    print_section("SIMPLIFIED TOPOLOGICAL ANALYSIS")
    print("(Using basic graph algorithms - for full analysis, install Gudhi)")

    homology = SimplifiedHomology()
    features = homology.detect_structural_features(graph_obj.graph)

    print("\nStructural Features:")
    print(f"  Number of Nodes:              {features['num_nodes']}")
    print(f"  Number of Edges:              {features['num_edges']}")
    print(f"  Is DAG:                       {features['is_dag']}")
    print(f"  Connected Components (b0):    {features['num_components']}")
    print(f"  Strong Components:            {features['num_strong_components']}")
    print(f"  Cycles Detected (H1 approx):  {features['num_cycles']}")

    if features['cycles']:
        print("\nExample Cycles:")
        for i, cycle in enumerate(features['cycles'][:5], 1):
            print(f"  {i}. {' -> '.join(cycle[:5])}{'...' if len(cycle) > 5 else ''}")

    # Analyze different filtrations
    print("\n" + "-" * 60)
    print("Filtration Analysis")
    print("-" * 60)

    filtrations = {
        'Degree': filtration_obj.degree_filtration(),
        'Depth': filtration_obj.depth_filtration(),
    }

    for name, filt in filtrations.items():
        print(f"\n{name} Filtration:")
        print(f"  Max value: {filt.max_value:.2f}")
        print(f"  Top nodes (latest in filtration):")
        for node, val in filt.ordering[-5:]:
            print(f"    {node}: {val:.2f}")

    # Complexity assessment
    print("\n" + "-" * 60)
    print("Complexity Assessment")
    print("-" * 60)

    complexity_score = 0.0

    # Factor 1: Cycles (bad)
    if not features['is_dag']:
        cycle_factor = min(1.0, features['num_cycles'] / 10.0)
        complexity_score += cycle_factor * 0.6
        print(f"  Cycle Complexity:     {cycle_factor:.2f} (weight: 0.6)")

    # Factor 2: Strong connectivity (can be good or bad)
    strong_ratio = features['num_strong_components'] / max(features['num_components'], 1)
    connectivity_factor = 1.0 - strong_ratio  # Lower is more connected
    complexity_score += connectivity_factor * 0.2
    print(f"  Connectivity Factor:  {connectivity_factor:.2f} (weight: 0.2)")

    # Factor 3: Average degree (higher = more complex)
    if features['num_nodes'] > 0:
        avg_degree = (2 * features['num_edges']) / features['num_nodes']
        degree_factor = min(1.0, avg_degree / 10.0)
        complexity_score += degree_factor * 0.2
        print(f"  Degree Factor:        {degree_factor:.2f} (weight: 0.2)")

    print(f"\n  Overall Complexity Score: {complexity_score:.2f}")

    if complexity_score < 0.3:
        interpretation = "Low complexity - clean, simple structure"
    elif complexity_score < 0.6:
        interpretation = "Moderate complexity - some optimization opportunities"
    else:
        interpretation = "High complexity - significant refactoring needed"

    print(f"  Interpretation: {interpretation}")

    return features, complexity_score


def analyze_with_full_homology(graph_obj, filtration_obj):
    """Analyze using full persistent homology (requires Gudhi)."""
    print_section("PERSISTENT HOMOLOGY ANALYSIS")
    print("(Full topological data analysis with Gudhi)")

    ph = PersistentHomology()
    features_analyzer = TopologicalFeatures()

    # Compute persistence for different filtrations
    filtrations_to_test = {
        'degree': filtration_obj.degree_filtration(),
        'depth': filtration_obj.depth_filtration(),
    }

    results = {}

    for filt_name, filt in filtrations_to_test.items():
        print(f"\n{filt_name.upper()} Filtration:")
        print("-" * 60)

        try:
            # Compute persistent homology
            diagram = ph.compute_persistence(
                graph_obj.graph,
                filt.values,
                max_dimension=2
            )

            # Analyze
            analysis = features_analyzer.analyze_persistence_diagram(diagram)

            print(f"  H0 features: {analysis['num_h0_features']}")
            print(f"  H1 features: {analysis['num_h1_features']}")
            print(f"  H2 features: {analysis['num_h2_features']}")

            if analysis['num_h1_features'] > 0:
                print(f"  H1 mean persistence: {analysis.get('h1_mean_persistence', 0):.3f}")
                print(f"  H1 max persistence:  {analysis.get('h1_max_persistence', 0):.3f}")

            # Generate full report
            report = features_analyzer.generate_report(diagram, graph_obj.graph)
            results[filt_name] = {'diagram': diagram, 'report': report}

        except Exception as e:
            print(f"  Error computing persistence: {e}")
            continue

    # Print detailed report for one filtration
    if results:
        print("\n" + "=" * 60)
        print("DETAILED REPORT (Degree Filtration)")
        print("=" * 60)
        print(results['degree']['report'])

    return results


def main():
    print("=" * 60)
    print("TReMA Demo: Topological Refinement Analysis")
    print("=" * 60)
    print()

    # Load the demo graph
    print("Loading demo dependency graph...")
    graph_path = Path(__file__).parent.parent / 'data' / 'demo' / 'minimal_demo_graph.pickle'

    if not graph_path.exists():
        print(f"Error: Demo graph not found at {graph_path}")
        print("Run 'python scripts/demo_ascii.py' first to generate it.")
        sys.exit(1)

    graph = DependencyGraph()
    graph.load(graph_path)
    print(f"  Loaded graph: {graph.graph.number_of_nodes()} nodes, "
          f"{graph.graph.number_of_edges()} edges")

    # Create filtration computer
    print("\nInitializing filtration computer...")
    filtration = GraphFiltration(graph.graph)

    # Choose analysis method based on Gudhi availability
    if GUDHI_AVAILABLE:
        print("  Gudhi detected - using full persistent homology")
        results = analyze_with_full_homology(graph, filtration)
    else:
        print("  Gudhi not available - using simplified analysis")
        print("  Install Gudhi for full features: pip install gudhi")
        results = analyze_with_simplified_homology(graph, filtration)

    print("\n" + "=" * 60)
    print("[OK] TReMA ANALYSIS COMPLETE")
    print("=" * 60)

    print("\nNext steps:")
    if not GUDHI_AVAILABLE:
        print("  1. Install Gudhi: pip install gudhi")
        print("  2. Re-run for full persistent homology analysis")
    else:
        print("  1. Apply to larger graphs (real Mathlib subsets)")
        print("  2. Compare multiple filtration strategies")
    print("  3. Visualize persistence diagrams")
    print("  4. Proceed to Phase 2: Sheaf cohomology")


if __name__ == "__main__":
    main()

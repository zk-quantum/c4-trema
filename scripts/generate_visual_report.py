#!/usr/bin/env python3
"""
Generate comprehensive visual reports for C^4-TReMA analysis.

Demonstrates both semantic (C^4) and topological (TReMA) visualization
capabilities on the group theory example.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from graph_extraction.lean_parser import LeanParser
from graph_extraction.dependency_graph import DependencyGraph
from sheaf.embeddings import SemanticEmbedding
from sheaf.semantic_sheaf import SemanticSheaf
from sheaf.cohomology import SheafCohomology
from sheaf.conflicts import ConflictAnalyzer
from visualization.semantic_viz import SemanticVisualizer
from visualization.topology_viz import TopologyVisualizer


def generate_semantic_report(output_dir: str = "visual_reports/semantic"):
    """Generate C^4 semantic analysis visual report."""
    print("\n" + "="*70)
    print("GENERATING C^4 SEMANTIC ANALYSIS VISUAL REPORT")
    print("="*70)

    # Build dependency graph from Lean file
    print("\n1. Building dependency graph from group_theory.lean...")
    lean_file = Path(__file__).parent.parent / "data" / "examples" / "group_theory.lean"

    if not lean_file.exists():
        print(f"[ERROR] Error: {lean_file} not found")
        return

    # Parse Lean file
    parser = LeanParser()
    definitions = parser.parse_file(str(lean_file))

    # Build dependency graph
    graph_builder = DependencyGraph()
    definitions_dict = {defn.name: defn for defn in definitions}
    graph_builder.build_from_definitions(definitions_dict)

    graph = graph_builder.graph
    print(f"   [OK] Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")

    # Generate embeddings
    print("\n2. Generating semantic embeddings...")
    embedder = SemanticEmbedding(embedding_dim=128)
    embeddings = embedder.embed_graph(graph)
    print(f"   [OK] Generated embeddings for {len(embeddings)} definitions")

    # Create semantic sheaf
    print("\n3. Creating semantic sheaf...")
    sheaf = SemanticSheaf(graph, embeddings)
    print(f"   [OK] Sheaf created")

    # Compute cohomology
    print("\n4. Computing sheaf cohomology...")
    cohomology = SheafCohomology(sheaf)
    h0 = cohomology.compute_h0()
    h1_space = cohomology.compute_h1_simple()
    betti = cohomology.compute_betti_numbers()

    print(f"   [OK] H0: {len(h0)} global sections")
    print(f"   [OK] H1: {len(h1_space)} obstructions")
    print(f"   [OK] Betti numbers: beta_0={betti['beta_0']}, beta_1={betti['beta_1']}")

    # Detect conflicts
    print("\n5. Detecting semantic conflicts...")
    analyzer = ConflictAnalyzer(sheaf)
    conflicts = analyzer.detect_conflicts()
    print(f"   [OK] {len(conflicts)} conflicts detected")

    for conflict in conflicts:
        nodes_str = ', '.join(conflict.affected_nodes[:2])  # First 2 nodes
        print(f"      - {conflict.conflict_type}: {nodes_str} (severity: {conflict.severity:.2f})")
        print(f"        {conflict.description}")

    # Generate visualizations
    print("\n6. Generating semantic visualizations...")
    visualizer = SemanticVisualizer(sheaf, analyzer)
    visualizer.generate_report(output_dir)

    print(f"\n{'='*70}")
    print("[OK] SEMANTIC VISUAL REPORT COMPLETE")
    print(f"{'='*70}")
    print(f"\nView visualizations in: {output_dir}/")
    print()


def generate_topological_report(output_dir: str = "visual_reports/topology"):
    """Generate TReMA topological analysis visual report."""
    print("\n" + "="*70)
    print("GENERATING TREMA TOPOLOGICAL ANALYSIS VISUAL REPORT")
    print("="*70)

    # Build dependency graph
    print("\n1. Building dependency graph from group_theory.lean...")
    lean_file = Path(__file__).parent.parent / "data" / "examples" / "group_theory.lean"

    if not lean_file.exists():
        print(f"[ERROR] Error: {lean_file} not found")
        return

    # Parse Lean file
    parser = LeanParser()
    definitions = parser.parse_file(str(lean_file))

    # Build dependency graph
    graph_builder = DependencyGraph()
    definitions_dict = {defn.name: defn for defn in definitions}
    graph_builder.build_from_definitions(definitions_dict)

    graph = graph_builder.graph
    print(f"   [OK] Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")

    # Generate visualizations
    print("\n2. Generating topological visualizations...")
    print("   (Computing persistent homology with Gudhi...)")

    visualizer = TopologyVisualizer(graph)
    visualizer.generate_report(output_dir)

    print(f"\n{'='*70}")
    print("[OK] TOPOLOGICAL VISUAL REPORT COMPLETE")
    print(f"{'='*70}")
    print(f"\nView visualizations in: {output_dir}/")
    print()


def print_analysis_summary():
    """Print summary of what visualizations show."""
    print("\n" + "="*70)
    print("VISUALIZATION GUIDE")
    print("="*70)
    print("""
SEMANTIC VISUALIZATIONS (C^4):
1. dependency_graph.png
   - Nodes sized by importance (degree)
   - Colors show abstraction level (blue=concrete, red=abstract)
   - Edge colors show semantic consistency (green=consistent, red=conflict)

2. conflict_heatmap.png
   - Adjacency matrix showing conflict severity between all pairs
   - Dark red = severe conflicts, light/white = consistent

3. conflict_distribution.png
   - Left: Bar chart of conflict types detected
   - Right: Histogram of conflict severities

4. semantic_consistency.png
   - Per-edge semantic consistency scores
   - Helps identify most problematic dependencies

5. abstraction_levels.png
   - Distribution of abstraction levels (if LLM embeddings used)
   - Shows concrete vs abstract definitions

TOPOLOGICAL VISUALIZATIONS (TReMA):
1. persistence_diagram.png
   - Scatter plot of topological features by persistence
   - Distance from diagonal = feature importance
   - Blue circles = H0 (components)
   - Red squares = H1 (loops)
   - Green triangles = H2 (voids)

2. barcode.png
   - Horizontal bars showing feature lifespans
   - Longer bars = more persistent features

3. betti_numbers.png
   - Summary bar chart of Betti numbers
   - beta_0 = number of components
   - beta_1 = number of loops/cycles
   - beta_2 = number of voids

4-6. filtration_t1.png, filtration_t2.png, filtration_t3.png
   - Dependency graph at 25%, 50%, 75% filtration thresholds
   - Shows how structure emerges as threshold increases
""")
    print("="*70)
    print()


def main():
    """Generate all visual reports."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate C^4-TReMA visual reports",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--semantic-only', action='store_true',
        help='Generate only semantic visualizations'
    )
    parser.add_argument(
        '--topology-only', action='store_true',
        help='Generate only topological visualizations'
    )
    parser.add_argument(
        '--output-dir', type=str, default='visual_reports',
        help='Base output directory (default: visual_reports)'
    )

    args = parser.parse_args()

    # Generate reports
    if args.topology_only:
        generate_topological_report(f"{args.output_dir}/topology")
    elif args.semantic_only:
        generate_semantic_report(f"{args.output_dir}/semantic")
    else:
        # Generate both
        generate_semantic_report(f"{args.output_dir}/semantic")
        generate_topological_report(f"{args.output_dir}/topology")

    # Print guide
    print_analysis_summary()

    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("""
1. Open the generated PNG files to explore visualizations
2. Compare semantic and topological perspectives
3. Use conflict detection to guide code improvements
4. For LLM-enhanced analysis, set ANTHROPIC_API_KEY and use LLMEmbedder

To regenerate with specific focus:
    python scripts/generate_visual_report.py --semantic-only
    python scripts/generate_visual_report.py --topology-only
""")
    print("="*70)
    print()


if __name__ == "__main__":
    main()

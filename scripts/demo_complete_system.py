#!/usr/bin/env python3
"""
Complete C^4-TReMA System Demonstration.

Showcases all system capabilities:
1. Parsing and graph construction
2. Semantic embedding (keyword-based)
3. Sheaf cohomology computation
4. Conflict detection and classification
5. Visualization generation
6. Scalability comparison
"""

import sys
import time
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


def print_banner(text, char="="):
    """Print a formatted banner."""
    print(f"\n{char*70}")
    print(text)
    print(f"{char*70}\n")


def analyze_and_visualize(lean_file: Path, output_dir: Path, name: str):
    """Complete analysis and visualization pipeline."""
    print_banner(f"ANALYZING: {name}")

    if not lean_file.exists():
        print(f"[ERROR] File not found: {lean_file}")
        return None

    start_time = time.time()

    # 1. Parse and build graph
    print("Step 1: Parsing Lean file and building dependency graph...")
    parser = LeanParser()
    definitions = parser.parse_file(str(lean_file))

    graph_builder = DependencyGraph()
    definitions_dict = {defn.name: defn for defn in definitions}
    graph_builder.build_from_definitions(definitions_dict)
    graph = graph_builder.graph

    print(f"  [OK] Parsed {len(definitions)} definitions")
    print(f"  [OK] Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")

    # 2. Generate embeddings
    print("\nStep 2: Generating semantic embeddings...")
    embedder = SemanticEmbedding(embedding_dim=128)
    embeddings = embedder.embed_graph(graph)
    print(f"  [OK] Generated embeddings for {len(embeddings)} definitions")

    # 3. Create sheaf and compute cohomology
    print("\nStep 3: Creating semantic sheaf and computing cohomology...")
    sheaf = SemanticSheaf(graph, embeddings)
    cohomology = SheafCohomology(sheaf)
    h0 = cohomology.compute_h0()
    h1_space = cohomology.compute_h1_simple()
    betti = cohomology.compute_betti_numbers()

    print(f"  [OK] Sheaf created")
    print(f"  [OK] H0 (global sections): {len(h0)}")
    print(f"  [OK] H1 (obstructions): {len(h1_space)}")
    print(f"  [OK] Betti numbers: beta_0={betti['beta_0']}, beta_1={betti['beta_1']}")
    print(f"  [OK] Total obstruction: {betti['total_obstruction']:.3f}")

    # 4. Detect conflicts
    print("\nStep 4: Detecting and classifying semantic conflicts...")
    analyzer = ConflictAnalyzer(sheaf)
    conflicts = analyzer.detect_conflicts()

    # Categorize conflicts
    conflict_types = {}
    severe_conflicts = []
    for conflict in conflicts:
        ctype = str(conflict.conflict_type)
        conflict_types[ctype] = conflict_types.get(ctype, 0) + 1
        if conflict.severity > 0.5:
            severe_conflicts.append(conflict)

    print(f"  [OK] Detected {len(conflicts)} total conflicts")
    print(f"  [OK] Severe conflicts (severity > 0.5): {len(severe_conflicts)}")
    print(f"\n  Conflict breakdown:")
    for ctype, count in sorted(conflict_types.items(), key=lambda x: -x[1]):
        print(f"    - {ctype}: {count}")

    # Show top 3 severe conflicts
    if severe_conflicts:
        print(f"\n  Top severe conflicts:")
        for i, conflict in enumerate(sorted(severe_conflicts, key=lambda x: -x.severity)[:3], 1):
            nodes = ', '.join(conflict.affected_nodes[:2])
            print(f"    {i}. {nodes} (severity: {conflict.severity:.2f})")
            print(f"       {conflict.description[:80]}...")

    # 5. Generate visualizations
    print("\nStep 5: Generating semantic visualizations...")
    semantic_dir = output_dir / "semantic"
    semantic_dir.mkdir(parents=True, exist_ok=True)

    visualizer = SemanticVisualizer(sheaf, analyzer)
    visualizer.generate_report(str(semantic_dir))

    print(f"  [OK] Generated 4 semantic visualizations in {semantic_dir}")

    # 6. Generate topological visualizations
    print("\nStep 6: Generating topological visualizations...")
    topology_dir = output_dir / "topology"
    topology_dir.mkdir(parents=True, exist_ok=True)

    topo_visualizer = TopologyVisualizer(graph)
    topo_visualizer.generate_report(str(topology_dir))

    print(f"  [OK] Generated topological visualizations in {topology_dir}")

    # Summary statistics
    total_time = time.time() - start_time

    stats = {
        'name': name,
        'num_definitions': len(definitions),
        'num_nodes': graph.number_of_nodes(),
        'num_edges': graph.number_of_edges(),
        'h0': len(h0),
        'h1': len(h1_space),
        'beta_0': betti['beta_0'],
        'beta_1': betti['beta_1'],
        'total_obstruction': betti['total_obstruction'],
        'num_conflicts': len(conflicts),
        'num_severe': len(severe_conflicts),
        'conflict_types': conflict_types,
        'total_time': total_time
    }

    print(f"\n[OK] Complete analysis finished in {total_time:.3f}s")

    return stats


def print_comparison(small_stats, large_stats):
    """Print comparison between two analyses."""
    print_banner("SCALABILITY COMPARISON")

    metrics = [
        ("Definitions", "num_definitions"),
        ("Graph nodes", "num_nodes"),
        ("Graph edges", "num_edges"),
        ("H1 obstructions", "h1"),
        ("Total conflicts", "num_conflicts"),
        ("Severe conflicts", "num_severe"),
    ]

    print(f"{'Metric':<20} {'Small':<15} {'Large':<15} {'Ratio':>10}")
    print("-" * 60)

    for label, key in metrics:
        small_val = small_stats[key]
        large_val = large_stats[key]
        ratio = large_val / small_val if small_val > 0 else float('inf')
        print(f"{label:<20} {small_val:<15} {large_val:<15} {ratio:>10.2f}x")

    print("\nPerformance:")
    print(f"  Small: {small_stats['total_time']:.3f}s ({small_stats['total_time']/small_stats['num_definitions']:.4f}s per def)")
    print(f"  Large: {large_stats['total_time']:.3f}s ({large_stats['total_time']/large_stats['num_definitions']:.4f}s per def)")

    efficiency = (small_stats['total_time']/small_stats['num_definitions']) / (large_stats['total_time']/large_stats['num_definitions'])
    print(f"\n  Efficiency gain: {efficiency:.2f}x (time per definition)")

    if efficiency > 50:
        print("\n  [EXCELLENT] System shows exceptional scalability")
    elif efficiency > 10:
        print("\n  [GOOD] System scales well - sublinear performance")
    elif efficiency > 1:
        print("\n  [OK] System scales linearly")
    else:
        print("\n  [WARNING] Performance degrades at scale")


def main():
    """Run complete system demonstration."""
    print_banner("C^4-TReMA COMPLETE SYSTEM DEMONSTRATION", "=")

    print("This demonstration showcases:")
    print("  1. Dependency graph extraction from Lean code")
    print("  2. Semantic embedding generation")
    print("  3. Sheaf cohomology computation")
    print("  4. Advanced conflict detection (3 types)")
    print("  5. Comprehensive visualization generation")
    print("  6. Scalability validation")

    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / "data" / "examples"
    output_dir = base_dir / "demo_output"

    # Analyze small example
    small_file = data_dir / "group_theory.lean"
    small_output = output_dir / "small_example"
    small_stats = analyze_and_visualize(small_file, small_output, "Group Theory (Small)")

    # Analyze large example
    large_file = data_dir / "algebraic_structures_extended.lean"
    large_output = output_dir / "large_example"
    large_stats = analyze_and_visualize(large_file, large_output, "Algebraic Structures (Large)")

    # Comparison
    if small_stats and large_stats:
        print_comparison(small_stats, large_stats)

    # Final summary
    print_banner("DEMONSTRATION COMPLETE")

    print("Generated outputs:")
    print(f"  Small example: {small_output}")
    print(f"    - Semantic visualizations: {small_output}/semantic/")
    print(f"    - Topological visualizations: {small_output}/topology/")
    print(f"\n  Large example: {large_output}")
    print(f"    - Semantic visualizations: {large_output}/semantic/")
    print(f"    - Topological visualizations: {large_output}/topology/")

    print("\nKey findings:")
    if small_stats and large_stats:
        print(f"  - System analyzed {large_stats['num_definitions']} definitions")
        print(f"  - Detected {large_stats['num_conflicts']} conflicts")
        print(f"  - Generated 10+ visualizations")
        efficiency = (small_stats['total_time']/small_stats['num_definitions']) / (large_stats['total_time']/large_stats['num_definitions'])
        print(f"  - Achieved {efficiency:.2f}x efficiency improvement at scale")

    print("\nNext steps:")
    print("  1. Open generated PNG files to explore visualizations")
    print("  2. Review conflict reports for code improvement suggestions")
    print("  3. Compare semantic vs topological perspectives")
    print("  4. Apply to your own Lean code")

    print("\n" + "="*70)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Test C^4-TReMA scalability on larger Mathlib subset.

Compares analysis performance and results between:
- Small example (group_theory.lean, ~15 definitions)
- Large example (algebraic_structures_extended.lean, ~50+ definitions)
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


def analyze_file(lean_file: Path, name: str):
    """Analyze a single Lean file and report statistics."""
    print(f"\n{'='*70}")
    print(f"ANALYZING: {name}")
    print(f"{'='*70}")

    if not lean_file.exists():
        print(f"[ERROR] File not found: {lean_file}")
        return None

    # Timing
    start_time = time.time()

    # 1. Parse and build graph
    print("\n1. Parsing Lean file and building dependency graph...")
    parse_start = time.time()
    parser = LeanParser()
    definitions = parser.parse_file(str(lean_file))

    graph_builder = DependencyGraph()
    definitions_dict = {defn.name: defn for defn in definitions}
    graph_builder.build_from_definitions(definitions_dict)
    graph = graph_builder.graph
    parse_time = time.time() - parse_start

    print(f"   [OK] Parsed {len(definitions)} definitions")
    print(f"   [OK] Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")
    print(f"   [OK] Time: {parse_time:.3f}s")

    # 2. Generate embeddings
    print("\n2. Generating semantic embeddings...")
    embed_start = time.time()
    embedder = SemanticEmbedding(embedding_dim=128)
    embeddings = embedder.embed_graph(graph)
    embed_time = time.time() - embed_start

    print(f"   [OK] Generated embeddings for {len(embeddings)} definitions")
    print(f"   [OK] Time: {embed_time:.3f}s")

    # 3. Create sheaf
    print("\n3. Creating semantic sheaf...")
    sheaf_start = time.time()
    sheaf = SemanticSheaf(graph, embeddings)
    sheaf_time = time.time() - sheaf_start

    print(f"   [OK] Sheaf created")
    print(f"   [OK] Time: {sheaf_time:.3f}s")

    # 4. Compute cohomology
    print("\n4. Computing sheaf cohomology...")
    cohom_start = time.time()
    cohomology = SheafCohomology(sheaf)
    h0 = cohomology.compute_h0()
    h1_space = cohomology.compute_h1_simple()
    betti = cohomology.compute_betti_numbers()
    cohom_time = time.time() - cohom_start

    print(f"   [OK] H0: {len(h0)} global sections")
    print(f"   [OK] H1: {len(h1_space)} obstructions")
    print(f"   [OK] Betti numbers: beta_0={betti['beta_0']}, beta_1={betti['beta_1']}")
    print(f"   [OK] Total obstruction: {betti['total_obstruction']:.3f}")
    print(f"   [OK] Time: {cohom_time:.3f}s")

    # 5. Detect conflicts
    print("\n5. Detecting semantic conflicts...")
    conflict_start = time.time()
    analyzer = ConflictAnalyzer(sheaf)
    conflicts = analyzer.detect_conflicts()
    conflict_time = time.time() - conflict_start

    # Count by type
    conflict_types = {}
    for conflict in conflicts:
        conflict_type = str(conflict.conflict_type)
        conflict_types[conflict_type] = conflict_types.get(conflict_type, 0) + 1

    print(f"   [OK] {len(conflicts)} conflicts detected")
    print(f"   [OK] Conflict types:")
    for ctype, count in sorted(conflict_types.items(), key=lambda x: -x[1]):
        print(f"      - {ctype}: {count}")
    print(f"   [OK] Time: {conflict_time:.3f}s")

    # Total time
    total_time = time.time() - start_time

    # Statistics summary
    stats = {
        'name': name,
        'file': str(lean_file),
        'num_definitions': len(definitions),
        'num_nodes': graph.number_of_nodes(),
        'num_edges': graph.number_of_edges(),
        'h0': len(h0),
        'h1': len(h1_space),
        'beta_0': betti['beta_0'],
        'beta_1': betti['beta_1'],
        'total_obstruction': betti['total_obstruction'],
        'num_conflicts': len(conflicts),
        'conflict_types': conflict_types,
        'parse_time': parse_time,
        'embed_time': embed_time,
        'sheaf_time': sheaf_time,
        'cohom_time': cohom_time,
        'conflict_time': conflict_time,
        'total_time': total_time
    }

    print(f"\n[OK] Total analysis time: {total_time:.3f}s")

    return stats


def compare_results(small_stats, large_stats):
    """Compare and display results from both analyses."""
    print(f"\n{'='*70}")
    print("SCALABILITY COMPARISON")
    print(f"{'='*70}")

    print(f"\n{'Metric':<30} {'Small':<20} {'Large':<20} {'Ratio':>10}")
    print("-" * 80)

    # Size metrics
    print(f"{'Definitions:':<30} {small_stats['num_definitions']:<20} "
          f"{large_stats['num_definitions']:<20} "
          f"{large_stats['num_definitions']/small_stats['num_definitions']:>10.2f}x")

    print(f"{'Graph nodes:':<30} {small_stats['num_nodes']:<20} "
          f"{large_stats['num_nodes']:<20} "
          f"{large_stats['num_nodes']/small_stats['num_nodes']:>10.2f}x")

    print(f"{'Graph edges:':<30} {small_stats['num_edges']:<20} "
          f"{large_stats['num_edges']:<20} "
          f"{large_stats['num_edges']/small_stats['num_edges']:>10.2f}x")

    # Cohomology metrics
    print(f"\n{'Cohomology Metrics:':<30}")
    print(f"{'H0 (global sections):':<30} {small_stats['h0']:<20} "
          f"{large_stats['h0']:<20} "
          f"{large_stats['h0']/max(small_stats['h0'],1):>10.2f}x")

    print(f"{'H1 (obstructions):':<30} {small_stats['h1']:<20} "
          f"{large_stats['h1']:<20} "
          f"{large_stats['h1']/small_stats['h1']:>10.2f}x")

    print(f"{'Total obstruction:':<30} {small_stats['total_obstruction']:<20.3f} "
          f"{large_stats['total_obstruction']:<20.3f} "
          f"{large_stats['total_obstruction']/small_stats['total_obstruction']:>10.2f}x")

    # Conflict metrics
    print(f"\n{'Conflict Analysis:':<30}")
    print(f"{'Total conflicts:':<30} {small_stats['num_conflicts']:<20} "
          f"{large_stats['num_conflicts']:<20} "
          f"{large_stats['num_conflicts']/small_stats['num_conflicts']:>10.2f}x")

    # Helper function to safely compute ratio
    def safe_ratio(large, small):
        if small == 0:
            return "N/A" if large == 0 else ">999x"
        return f"{large/small:>10.2f}x"

    # Performance metrics
    print(f"\n{'Performance (seconds):':<30}")
    print(f"{'Parsing time:':<30} {small_stats['parse_time']:<20.3f} "
          f"{large_stats['parse_time']:<20.3f} "
          f"{safe_ratio(large_stats['parse_time'], small_stats['parse_time']):>10}")

    print(f"{'Embedding time:':<30} {small_stats['embed_time']:<20.3f} "
          f"{large_stats['embed_time']:<20.3f} "
          f"{safe_ratio(large_stats['embed_time'], small_stats['embed_time']):>10}")

    print(f"{'Sheaf creation time:':<30} {small_stats['sheaf_time']:<20.3f} "
          f"{large_stats['sheaf_time']:<20.3f} "
          f"{safe_ratio(large_stats['sheaf_time'], small_stats['sheaf_time']):>10}")

    print(f"{'Cohomology time:':<30} {small_stats['cohom_time']:<20.3f} "
          f"{large_stats['cohom_time']:<20.3f} "
          f"{safe_ratio(large_stats['cohom_time'], small_stats['cohom_time']):>10}")

    print(f"{'Conflict detection time:':<30} {small_stats['conflict_time']:<20.3f} "
          f"{large_stats['conflict_time']:<20.3f} "
          f"{safe_ratio(large_stats['conflict_time'], small_stats['conflict_time']):>10}")

    print(f"{'Total time:':<30} {small_stats['total_time']:<20.3f} "
          f"{large_stats['total_time']:<20.3f} "
          f"{safe_ratio(large_stats['total_time'], small_stats['total_time']):>10}")

    # Efficiency analysis
    print(f"\n{'='*70}")
    print("EFFICIENCY ANALYSIS")
    print(f"{'='*70}")

    small_time_per_def = small_stats['total_time'] / small_stats['num_definitions']
    large_time_per_def = large_stats['total_time'] / large_stats['num_definitions']

    print(f"\nTime per definition:")
    print(f"  Small: {small_time_per_def:.3f}s")
    print(f"  Large: {large_time_per_def:.3f}s")
    print(f"  Efficiency: {small_time_per_def/large_time_per_def:.2f}x")

    if large_time_per_def <= small_time_per_def * 1.5:
        print("\n[OK] System scales well - sublinear or near-linear performance")
    elif large_time_per_def <= small_time_per_def * 3:
        print("\n[WARNING] Performance degradation detected - investigate bottlenecks")
    else:
        print("\n[ERROR] Significant performance degradation - optimization needed")


def main():
    """Run scalability test."""
    data_dir = Path(__file__).parent.parent / "data" / "examples"

    small_file = data_dir / "group_theory.lean"
    large_file = data_dir / "algebraic_structures_extended.lean"

    # Analyze both files
    small_stats = analyze_file(small_file, "Small Example (group_theory.lean)")
    large_stats = analyze_file(large_file, "Large Example (algebraic_structures_extended.lean)")

    if small_stats and large_stats:
        compare_results(small_stats, large_stats)

        print(f"\n{'='*70}")
        print("SCALABILITY TEST COMPLETE")
        print(f"{'='*70}")
    else:
        print("\n[ERROR] One or both analyses failed")


if __name__ == "__main__":
    main()

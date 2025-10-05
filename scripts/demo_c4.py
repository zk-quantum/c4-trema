#!/usr/bin/env python3
"""
C^4 Demo: Crystalline Cohomology for Code Comprehension

Demonstrates semantic analysis of dependency graphs using sheaf cohomology.

This script:
1. Loads a dependency graph
2. Builds semantic embeddings
3. Constructs a semantic sheaf
4. Computes sheaf cohomology (H^0, H^1)
5. Detects semantic conflicts
6. Generates refactoring recommendations

C^4 upgrades TReMA from structural to semantic analysis.
"""

import sys
from pathlib import Path
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from graph_extraction.dependency_graph import DependencyGraph
from sheaf.embeddings import SemanticEmbedding
from sheaf.semantic_sheaf import SemanticSheaf, build_semantic_sheaf
from sheaf.cohomology import SheafCohomology
from sheaf.conflicts import ConflictAnalyzer


def print_section(title):
    """Print section header."""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def main():
    print("=" * 60)
    print("C^4 Demo: Crystalline Cohomology for Code Comprehension")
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

    # Build semantic sheaf
    print_section("SEMANTIC SHEAF CONSTRUCTION")
    print("Building semantic embeddings...")

    embedder = SemanticEmbedding(embedding_dim=128)
    embeddings = embedder.embed_graph(graph.graph)

    print(f"  Created embeddings for {len(embeddings)} nodes")
    print(f"  Embedding dimension: {embedder.embedding_dim}")

    # Show some sample embeddings
    print("\nSample Semantic Vectors:")
    for node in list(embeddings.keys())[:3]:
        vec = embeddings[node]
        print(f"  {node}:")
        print(f"    Concepts: {', '.join(list(vec.concepts)[:5]) if vec.concepts else 'none'}")
        print(f"    Axioms: {len(vec.axioms)} foundational axioms")
        print(f"    Vector norm: {len(vec.vector):.3f}")

    print("\nConstructing semantic sheaf...")
    sheaf = SemanticSheaf(graph.graph, embeddings)
    print("  Sheaf construction complete")

    # Analyze semantic consistency
    print_section("SEMANTIC CONSISTENCY ANALYSIS")
    consistency = sheaf.analyze_consistency()

    print(f"Graph Statistics:")
    print(f"  Nodes: {consistency['num_nodes']}")
    print(f"  Edges: {consistency['num_edges']}")
    print(f"  Global sections: {consistency['global_sections']}")
    print()

    print(f"Consistency Metrics:")
    print(f"  Mean similarity: {consistency.get('mean_consistency', 0):.3f}")
    print(f"  Min similarity: {consistency.get('min_consistency', 0):.3f}")
    print(f"  Inconsistent edges: {consistency.get('num_inconsistent', 0)}")
    print()

    if consistency.get('consistency_scores'):
        print("Sample Edge Consistencies:")
        for score in consistency['consistency_scores'][:5]:
            edge = score['edge']
            sim = score['similarity']
            consistent = "YES" if score['is_consistent'] else "NO"
            print(f"  {edge[0]} -> {edge[1]}: {sim:.3f} ({consistent})")

    # Compute sheaf cohomology
    print_section("SHEAF COHOMOLOGY COMPUTATION")
    print("Computing H^0 (global sections)...")

    cohomology = SheafCohomology(sheaf)
    h0 = cohomology.compute_h0()

    print(f"  H^0 dimension: {len(h0)}")

    if h0:
        print("  Global sections exist - semantics are globally consistent")
    else:
        print("  No global sections - semantic obstructions present")

    print("\nComputing H^1 (obstructions)...")
    h1 = cohomology.compute_h1_simple()

    print(f"  H^1 cocycles: {len(h1)}")

    if h1:
        total_obstruction = sum(c.norm for c in h1)
        print(f"  Total obstruction: {total_obstruction:.3f}")

        print("\n  Top Obstructions:")
        for i, cocycle in enumerate(h1[:3], 1):
            print(f"    {i}. Magnitude: {cocycle.norm:.3f}")
            if cocycle.cycle:
                cycle_str = ' -> '.join(cocycle.cycle[:4])
                if len(cocycle.cycle) > 4:
                    cycle_str += ' -> ...'
                print(f"       Cycle: {cycle_str}")
            else:
                edges = list(cocycle.data.keys())[:2]
                for edge in edges:
                    print(f"       Edge: {edge[0]} -> {edge[1]}")
    else:
        print("  No obstructions detected")

    print("\nBetti Numbers:")
    betti = cohomology.compute_betti_numbers()
    print(f"  beta^0: {betti['beta_0']}")
    print(f"  beta^1: {betti['beta_1']}")

    # Generate cohomology report
    print_section("COHOMOLOGY ANALYSIS REPORT")
    report = cohomology.generate_report()
    print(report)

    # Detect semantic conflicts
    print_section("SEMANTIC CONFLICT DETECTION")
    print("Analyzing semantic conflicts...")

    analyzer = ConflictAnalyzer(sheaf)
    conflicts = analyzer.detect_conflicts()

    print(f"\nDetected {len(conflicts)} semantic conflicts")

    if conflicts:
        print("\nTop Conflicts:")
        for i, conflict in enumerate(conflicts[:5], 1):
            print(f"\n{i}. {conflict.conflict_type.value.upper()}")
            print(f"   Severity: {conflict.severity:.2f}")
            print(f"   Nodes: {', '.join(conflict.affected_nodes[:3])}")
            if len(conflict.affected_nodes) > 3:
                print(f"          (and {len(conflict.affected_nodes) - 3} more)")
            print(f"   Description: {conflict.description[:150]}...")
            if conflict.suggested_fix:
                print(f"   Fix: {conflict.suggested_fix[:150]}...")

    # Conceptual debt analysis
    print_section("CONCEPTUAL DEBT ANALYSIS")
    debt = analyzer.analyze_conceptual_debt()

    print(f"Debt Score: {debt['debt_score']:.2f} / 1.00")
    print(f"Total Conflicts: {debt['total_conflicts']}")
    print()

    print("Severity Distribution:")
    print(f"  High:   {debt['severity_distribution']['high']}")
    print(f"  Medium: {debt['severity_distribution']['medium']}")
    print(f"  Low:    {debt['severity_distribution']['low']}")
    print()

    if debt['conflict_types']:
        print("Conflict Types:")
        for conflict_type, count in debt['conflict_types'].items():
            print(f"  {conflict_type}: {count}")

    # Generate refactoring plan
    print_section("REFACTORING PLAN")
    plan = analyzer.generate_refactoring_plan()
    print(plan)

    # Save results
    print_section("SAVING RESULTS")

    output_dir = Path(__file__).parent.parent / 'data' / 'demo'
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save debt analysis as JSON
    output_file = output_dir / 'c4_analysis.json'
    with open(output_file, 'w') as f:
        json.dump(debt, f, indent=2)

    print(f"Saved analysis to: {output_file}")

    # Save reports as text
    report_file = output_dir / 'c4_report.txt'
    with open(report_file, 'w') as f:
        f.write("C^4 ANALYSIS REPORT\n")
        f.write("=" * 60 + "\n\n")
        f.write("COHOMOLOGY REPORT\n")
        f.write("-" * 60 + "\n")
        f.write(report + "\n\n")
        f.write("REFACTORING PLAN\n")
        f.write("-" * 60 + "\n")
        f.write(plan + "\n")

    print(f"Saved reports to: {report_file}")

    print("\n" + "=" * 60)
    print("[OK] C^4 ANALYSIS COMPLETE")
    print("=" * 60)

    print("\nKey Insights:")
    print(f"  1. Structural (TReMA): Use 'python scripts/demo_trema.py'")
    print(f"  2. Semantic (C^4): This analysis")
    print(f"  3. Debt Score: {debt['debt_score']:.2f}")
    print(f"  4. Cohomological Obstructions (H^1): {betti['beta_1']}")

    print("\nNext steps:")
    print("  1. Review the refactoring plan above")
    print("  2. Apply suggested fixes to reduce conceptual debt")
    print("  3. Re-run analysis to verify improvements")
    print("  4. Try on real Mathlib subsets for production use")


if __name__ == "__main__":
    main()

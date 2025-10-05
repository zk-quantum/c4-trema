#!/usr/bin/env python3
"""
Analyze Real Mathematical Example

Demonstrates C^4 analysis on realistic group theory code with
intentional semantic conflicts.

This shows how C^4 detects:
- Concept mismatches (additive vs multiplicative notation)
- Abstraction leaks (concrete vs abstract structures)
- Axiom inconsistencies (missing or conflicting axioms)
- Type confusion (monoid presented as group)
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from graph_extraction.lean_parser import LeanParser
from graph_extraction.dependency_graph import DependencyGraph
from topology.filtration import GraphFiltration
from topology.homology import SimplifiedHomology, GUDHI_AVAILABLE
from topology.features import TopologicalFeatures
from sheaf.embeddings import SemanticEmbedding
from sheaf.semantic_sheaf import SemanticSheaf
from sheaf.cohomology import SheafCohomology
from sheaf.conflicts import ConflictAnalyzer

if GUDHI_AVAILABLE:
    from topology.homology import PersistentHomology


def print_section(title, char="="):
    """Print section header."""
    print("\n" + char * 70)
    print(title)
    print(char * 70)


def main():
    print("=" * 70)
    print("REAL EXAMPLE ANALYSIS: Group Theory with Semantic Conflicts")
    print("=" * 70)
    print()

    # Parse the Lean file
    print_section("PARSING LEAN FILE", "-")
    lean_file = Path(__file__).parent.parent / 'data' / 'examples' / 'group_theory.lean'

    if not lean_file.exists():
        print(f"Error: File not found: {lean_file}")
        sys.exit(1)

    parser = LeanParser()
    print(f"Parsing: {lean_file.name}")

    definitions = parser.parse_file(str(lean_file))
    print(f"  Found {len(definitions)} definitions")

    # Show some definitions
    print("\nSample Definitions:")
    for defn in list(definitions)[:5]:
        print(f"  - {defn.name} ({defn.kind})")

    # Build dependency graph
    print_section("BUILDING DEPENDENCY GRAPH", "-")
    graph_builder = DependencyGraph()

    # Convert list to dictionary
    definitions_dict = {defn.name: defn for defn in definitions}
    graph_builder.build_from_definitions(definitions_dict)

    graph = graph_builder.graph
    print(f"  Nodes: {graph.number_of_nodes()}")
    print(f"  Edges: {graph.number_of_edges()}")

    # Check for cycles
    import networkx as nx
    is_dag = nx.is_directed_acyclic_graph(graph)
    print(f"  Is DAG: {is_dag}")

    if not is_dag:
        try:
            cycles = list(nx.simple_cycles(graph))
            print(f"  Cycles found: {len(cycles)}")
        except:
            print(f"  Cycles: Could not detect")

    # Save graph
    output_dir = Path(__file__).parent.parent / 'data' / 'examples'
    output_dir.mkdir(parents=True, exist_ok=True)

    graph_file = output_dir / 'group_theory_graph.pickle'
    graph_builder.save(graph_file)
    print(f"\n  Saved graph to: {graph_file}")

    # Phase 1: TReMA Analysis
    print_section("PHASE 1: TReMA STRUCTURAL ANALYSIS")

    filtration = GraphFiltration(graph)
    degree_filt = filtration.degree_filtration()

    print("\nFiltration Statistics:")
    print(f"  Max filtration value: {degree_filt.max_value:.2f}")
    print(f"  Top nodes by degree:")
    for node, val in degree_filt.ordering[-5:]:
        print(f"    {node}: {val:.2f}")

    if GUDHI_AVAILABLE:
        print("\nComputing Persistent Homology...")
        ph = PersistentHomology()
        diagram = ph.compute_persistence(graph, degree_filt.values, max_dimension=2)

        features_analyzer = TopologicalFeatures()
        analysis = features_analyzer.analyze_persistence_diagram(diagram)

        print(f"  H0 features: {analysis['num_h0_features']}")
        print(f"  H1 features: {analysis['num_h1_features']}")
        print(f"  H2 features: {analysis['num_h2_features']}")

        if analysis['num_h1_features'] > 0:
            print(f"  H1 mean persistence: {analysis.get('h1_mean_persistence', 0):.3f}")

        report = features_analyzer.generate_report(diagram, graph)
        print("\n" + "-" * 70)
        print("TReMA Report:")
        print("-" * 70)
        print(report)
    else:
        print("\nUsing simplified homology (Gudhi not available)...")
        homology = SimplifiedHomology()
        features = homology.detect_structural_features(graph)

        print(f"  Connected components: {features['num_components']}")
        print(f"  Strong components: {features['num_strong_components']}")
        print(f"  Cycles: {features['num_cycles']}")

    # Phase 2: C^4 Semantic Analysis
    print_section("PHASE 2: C^4 SEMANTIC ANALYSIS")

    print("Building semantic embeddings...")
    embedder = SemanticEmbedding(embedding_dim=128)
    embeddings = embedder.embed_graph(graph)

    print(f"  Created {len(embeddings)} semantic vectors")

    # Show embeddings for key concepts
    print("\nKey Concept Embeddings:")
    key_concepts = ['Group', 'AddGroup', 'AbelianGroup', 'Ring', 'Field']
    for concept in key_concepts:
        if concept in embeddings:
            vec = embeddings[concept]
            concepts_str = ', '.join(list(vec.concepts)[:5]) if vec.concepts else 'none'
            print(f"  {concept}:")
            print(f"    Concepts: {concepts_str}")
            print(f"    Axioms: {len(vec.axioms)}")

    print("\nConstructing semantic sheaf...")
    sheaf = SemanticSheaf(graph, embeddings)

    print("Analyzing semantic consistency...")
    consistency = sheaf.analyze_consistency()

    print(f"\n  Mean consistency: {consistency.get('mean_consistency', 0):.3f}")
    print(f"  Min consistency: {consistency.get('min_consistency', 0):.3f}")
    print(f"  Inconsistent edges: {consistency.get('num_inconsistent', 0)}")

    # Show most inconsistent edges
    if consistency.get('consistency_scores'):
        print("\n  Most Inconsistent Dependencies:")
        sorted_scores = sorted(
            consistency['consistency_scores'],
            key=lambda x: x['similarity']
        )
        for score in sorted_scores[:5]:
            edge = score['edge']
            sim = score['similarity']
            print(f"    {edge[0]} -> {edge[1]}: {sim:.3f}")

    print("\nComputing sheaf cohomology...")
    cohomology = SheafCohomology(sheaf)

    h0 = cohomology.compute_h0()
    h1 = cohomology.compute_h1_simple()
    betti = cohomology.compute_betti_numbers()

    print(f"  beta^0 (global sections): {betti['beta_0']}")
    print(f"  beta^1 (obstructions): {betti['beta_1']}")
    print(f"  Total obstruction: {betti['total_obstruction']:.3f}")

    print("\n" + "-" * 70)
    print("Cohomology Report:")
    print("-" * 70)
    report = cohomology.generate_report()
    print(report)

    # Detect conflicts
    print_section("SEMANTIC CONFLICT DETECTION")

    analyzer = ConflictAnalyzer(sheaf)
    conflicts = analyzer.detect_conflicts()

    print(f"\nDetected {len(conflicts)} semantic conflicts")

    if conflicts:
        print("\nTop Conflicts by Severity:")
        for i, conflict in enumerate(conflicts[:10], 1):
            print(f"\n{i}. {conflict.conflict_type.value.upper()}")
            print(f"   Severity: {conflict.severity:.2f}")
            print(f"   Nodes: {', '.join(conflict.affected_nodes[:4])}")
            if len(conflict.affected_nodes) > 4:
                print(f"          (and {len(conflict.affected_nodes) - 4} more)")
            print(f"   {conflict.description[:120]}...")
            if conflict.suggested_fix:
                print(f"   FIX: {conflict.suggested_fix[:120]}...")

    # Conceptual debt analysis
    print_section("CONCEPTUAL DEBT ANALYSIS")

    debt = analyzer.analyze_conceptual_debt()

    print(f"\nDebt Score: {debt['debt_score']:.2f} / 1.00")
    print(f"Total Conflicts: {debt['total_conflicts']}")

    print("\nSeverity Distribution:")
    print(f"  High:   {debt['severity_distribution']['high']}")
    print(f"  Medium: {debt['severity_distribution']['medium']}")
    print(f"  Low:    {debt['severity_distribution']['low']}")

    if debt['conflict_types']:
        print("\nConflict Type Breakdown:")
        for conflict_type, count in sorted(
            debt['conflict_types'].items(),
            key=lambda x: x[1],
            reverse=True
        ):
            print(f"  {conflict_type}: {count}")

    # Refactoring plan
    print_section("REFACTORING RECOMMENDATIONS")
    plan = analyzer.generate_refactoring_plan()
    print(plan)

    # Comparison: TReMA vs C^4
    print_section("COMPARISON: TReMA vs C^4")

    print("\nTReMA (Structural Analysis):")
    if GUDHI_AVAILABLE:
        print(f"  - Detected {analysis['num_h1_features']} topological loops")
        print(f"  - {analysis['num_h0_features']} connected components")
        print(f"  - Complexity score: {analysis.get('complexity_score', 'N/A')}")
    else:
        print(f"  - {features['num_cycles']} graph cycles")
        print(f"  - {features['num_components']} connected components")
    print("  - Tells us: WHAT structural patterns exist")

    print("\nC^4 (Semantic Analysis):")
    print(f"  - Detected {len(conflicts)} semantic conflicts")
    print(f"  - Conceptual debt: {debt['debt_score']:.2f}")
    print(f"  - {debt['severity_distribution']['high']} high-severity issues")
    print("  - Tells us: WHY conflicts occur and HOW to fix them")

    print("\nKEY INSIGHT:")
    print("  TReMA shows structural complexity,")
    print("  C^4 reveals the semantic reasons behind it.")

    # Save results
    print_section("SAVING RESULTS", "-")

    import json

    results_file = output_dir / 'group_theory_analysis.json'
    with open(results_file, 'w') as f:
        json.dump({
            'file': str(lean_file),
            'definitions': len(definitions),
            'nodes': graph.number_of_nodes(),
            'edges': graph.number_of_edges(),
            'betti_numbers': betti,
            'conceptual_debt': debt,
            'top_conflicts': [c.to_dict() for c in conflicts[:10]]
        }, f, indent=2)

    print(f"Saved analysis to: {results_file}")

    report_file = output_dir / 'group_theory_report.txt'
    with open(report_file, 'w') as f:
        f.write("GROUP THEORY ANALYSIS REPORT\n")
        f.write("=" * 70 + "\n\n")
        f.write("COHOMOLOGY REPORT\n")
        f.write("-" * 70 + "\n")
        f.write(report + "\n\n")
        f.write("REFACTORING PLAN\n")
        f.write("-" * 70 + "\n")
        f.write(plan + "\n")

    print(f"Saved reports to: {report_file}")

    print("\n" + "=" * 70)
    print("[OK] REAL EXAMPLE ANALYSIS COMPLETE")
    print("=" * 70)

    print("\nNext steps:")
    print("  1. Review the detected conflicts above")
    print("  2. Compare TReMA vs C^4 insights")
    print("  3. Apply refactoring recommendations")
    print("  4. Try on larger Mathlib subsets")


if __name__ == "__main__":
    main()

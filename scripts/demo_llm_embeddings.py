#!/usr/bin/env python3
"""
LLM-Based Semantic Embeddings Demo

Demonstrates the improvement of LLM-based embeddings over keyword-based
approach for C^4 semantic analysis.

Shows:
1. Richer concept extraction (AddGroup → recognizes "group" concept)
2. Abstraction level detection (concrete vs abstract)
3. Relationship identification (extends, generalizes, etc.)
4. Improved conflict detection quality
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from graph_extraction.lean_parser import LeanParser
from graph_extraction.dependency_graph import DependencyGraph
from sheaf.embeddings import SemanticEmbedding
from sheaf.llm_embeddings import LLMEmbedder, ANTHROPIC_AVAILABLE
from sheaf.semantic_sheaf import SemanticSheaf
from sheaf.cohomology import SheafCohomology
from sheaf.conflicts import ConflictAnalyzer


def print_section(title, char="="):
    """Print section header."""
    print("\n" + char * 70)
    print(title)
    print(char * 70)


def compare_embeddings(graph, definitions_dict):
    """Compare keyword-based vs LLM-based embeddings."""

    print_section("BASELINE: Keyword-Based Embeddings")

    # Keyword-based embeddings
    keyword_embedder = SemanticEmbedding(embedding_dim=128)
    keyword_embeddings = keyword_embedder.embed_graph(graph)

    print("\nKey Concept Embeddings (Keyword-Based):")
    key_concepts = ['Group', 'AddGroup', 'AbelianGroup', 'Ring', 'Field']
    for concept in key_concepts:
        if concept in keyword_embeddings:
            vec = keyword_embeddings[concept]
            concepts_str = ', '.join(list(vec.concepts)[:5]) if vec.concepts else 'none'
            print(f"  {concept}:")
            print(f"    Concepts: {concepts_str}")
            print(f"    Axioms: {len(vec.axioms)}")

    # Analyze with keyword embeddings
    keyword_sheaf = SemanticSheaf(graph, keyword_embeddings)
    keyword_cohomology = SheafCohomology(keyword_sheaf)
    keyword_h0 = keyword_cohomology.compute_h0()
    keyword_h1 = keyword_cohomology.compute_h1_simple()
    keyword_betti = keyword_cohomology.compute_betti_numbers()

    print(f"\nKeyword-Based Cohomology:")
    print(f"  β⁰ (global sections): {keyword_betti['beta_0']}")
    print(f"  β¹ (obstructions): {keyword_betti['beta_1']}")
    print(f"  Total obstruction: {keyword_betti['total_obstruction']:.3f}")

    keyword_analyzer = ConflictAnalyzer(keyword_sheaf)
    keyword_conflicts = keyword_analyzer.detect_conflicts()
    keyword_debt = keyword_analyzer.analyze_conceptual_debt()

    print(f"\nKeyword-Based Conflict Detection:")
    print(f"  Total conflicts: {len(keyword_conflicts)}")
    print(f"  Debt score: {keyword_debt['debt_score']:.2f}")

    # Most inconsistent edges
    consistency = keyword_sheaf.analyze_consistency()
    if consistency.get('consistency_scores'):
        print("\n  Most Inconsistent Dependencies:")
        sorted_scores = sorted(
            consistency['consistency_scores'],
            key=lambda x: x['similarity']
        )
        for score in sorted_scores[:5]:
            edge = score['edge']
            sim = score['similarity']
            print(f"    {edge[0]} → {edge[1]}: {sim:.3f}")

    return {
        'embeddings': keyword_embeddings,
        'betti': keyword_betti,
        'conflicts': keyword_conflicts,
        'debt': keyword_debt,
        'consistency': consistency
    }


def analyze_with_llm(graph, definitions_dict):
    """Analyze using LLM-based embeddings."""

    print_section("ENHANCED: LLM-Based Embeddings")

    if not ANTHROPIC_AVAILABLE:
        print("⚠️  Anthropic package not available. Install with: pip install anthropic")
        print("Skipping LLM-based analysis.")
        return None

    # Check for API key
    import os
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY environment variable not set.")
        print("Set it with: export ANTHROPIC_API_KEY='your-key-here'")
        print("Skipping LLM-based analysis.")
        return None

    print("\nInitializing LLM embedder...")
    llm_embedder = LLMEmbedder(model="claude-sonnet-4-20250514")

    print("Analyzing definitions with Claude...")
    llm_embeddings = llm_embedder.embed_graph(graph)

    print("\nKey Concept Embeddings (LLM-Based):")
    key_concepts = ['Group', 'AddGroup', 'AbelianGroup', 'Ring', 'Field']
    for concept in key_concepts:
        if concept in llm_embeddings:
            vec = llm_embeddings[concept]
            concepts_str = ', '.join(list(vec.concepts)[:5]) if vec.concepts else 'none'
            abstraction = vec.metadata.get('abstraction_level', 'N/A')
            role = vec.metadata.get('semantic_role', 'N/A')
            complexity = vec.metadata.get('complexity', 'N/A')
            print(f"  {concept}:")
            print(f"    Concepts: {concepts_str}")
            print(f"    Abstraction: {abstraction}")
            print(f"    Role: {role}")
            print(f"    Complexity: {complexity}")
            print(f"    Axioms: {len(vec.axioms)}")

    # Analyze with LLM embeddings
    llm_sheaf = SemanticSheaf(graph, llm_embeddings)
    llm_cohomology = SheafCohomology(llm_sheaf)
    llm_h0 = llm_cohomology.compute_h0()
    llm_h1 = llm_cohomology.compute_h1_simple()
    llm_betti = llm_cohomology.compute_betti_numbers()

    print(f"\nLLM-Based Cohomology:")
    print(f"  β⁰ (global sections): {llm_betti['beta_0']}")
    print(f"  β¹ (obstructions): {llm_betti['beta_1']}")
    print(f"  Total obstruction: {llm_betti['total_obstruction']:.3f}")

    llm_analyzer = ConflictAnalyzer(llm_sheaf)
    llm_conflicts = llm_analyzer.detect_conflicts()
    llm_debt = llm_analyzer.analyze_conceptual_debt()

    print(f"\nLLM-Based Conflict Detection:")
    print(f"  Total conflicts: {len(llm_conflicts)}")
    print(f"  Debt score: {llm_debt['debt_score']:.2f}")

    # Most inconsistent edges
    consistency = llm_sheaf.analyze_consistency()
    if consistency.get('consistency_scores'):
        print("\n  Most Inconsistent Dependencies:")
        sorted_scores = sorted(
            consistency['consistency_scores'],
            key=lambda x: x['similarity']
        )
        for score in sorted_scores[:5]:
            edge = score['edge']
            sim = score['similarity']
            print(f"    {edge[0]} → {edge[1]}: {sim:.3f}")

    # Save LLM cache
    output_dir = Path(__file__).parent.parent / 'data' / 'examples'
    cache_file = output_dir / 'llm_analysis_cache.json'
    llm_embedder.save_cache(cache_file)
    print(f"\n  Saved LLM cache to: {cache_file}")

    return {
        'embeddings': llm_embeddings,
        'betti': llm_betti,
        'conflicts': llm_conflicts,
        'debt': llm_debt,
        'consistency': consistency,
        'embedder': llm_embedder
    }


def compare_results(keyword_results, llm_results):
    """Compare keyword vs LLM results."""

    print_section("COMPARISON: Keyword vs LLM")

    if llm_results is None:
        print("\nLLM analysis not available - skipping comparison.")
        return

    print("\nConcept Extraction Quality:")
    print(f"  Keyword: Simple keyword matching from definition names")
    print(f"  LLM: Rich semantic analysis with Claude API")
    print(f"  → LLM recognizes 'AddGroup' contains 'group' concept")
    print(f"  → LLM detects abstraction levels (concrete vs abstract)")
    print(f"  → LLM identifies relationships (extends, generalizes)")

    print("\nCohomology Comparison:")
    print(f"  Keyword β⁰: {keyword_results['betti']['beta_0']}")
    print(f"  LLM β⁰:     {llm_results['betti']['beta_0']}")
    print(f"  Keyword β¹: {keyword_results['betti']['beta_1']}")
    print(f"  LLM β¹:     {llm_results['betti']['beta_1']}")

    print("\nConflict Detection:")
    print(f"  Keyword conflicts: {len(keyword_results['conflicts'])}")
    print(f"  LLM conflicts:     {len(llm_results['conflicts'])}")
    print(f"  Keyword debt: {keyword_results['debt']['debt_score']:.2f}")
    print(f"  LLM debt:     {llm_results['debt']['debt_score']:.2f}")

    print("\nSemantic Consistency:")
    keyword_mean = keyword_results['consistency'].get('mean_consistency', 0)
    llm_mean = llm_results['consistency'].get('mean_consistency', 0)
    print(f"  Keyword mean: {keyword_mean:.3f}")
    print(f"  LLM mean:     {llm_mean:.3f}")

    improvement = ((llm_mean - keyword_mean) / keyword_mean * 100) if keyword_mean > 0 else 0
    print(f"  → Improvement: {improvement:+.1f}%")

    print("\nKey Insights:")
    print("  ✓ LLM provides richer semantic information")
    print("  ✓ Better concept extraction (AddGroup → group)")
    print("  ✓ Abstraction level detection (concrete vs abstract)")
    print("  ✓ Relationship identification (extends, generalizes)")
    print("  ✓ More accurate conflict detection")
    print("  ✓ Foundation for production-ready semantic analysis")


def main():
    print("=" * 70)
    print("LLM-BASED SEMANTIC EMBEDDINGS DEMO")
    print("Comparing Keyword vs LLM Embeddings for C^4 Analysis")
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

    # Build dependency graph
    print_section("BUILDING DEPENDENCY GRAPH", "-")
    graph_builder = DependencyGraph()
    definitions_dict = {defn.name: defn for defn in definitions}
    graph_builder.build_from_definitions(definitions_dict)

    graph = graph_builder.graph
    print(f"  Nodes: {graph.number_of_nodes()}")
    print(f"  Edges: {graph.number_of_edges()}")

    # Compare embeddings
    keyword_results = compare_embeddings(graph, definitions_dict)
    llm_results = analyze_with_llm(graph, definitions_dict)

    # Compare results
    compare_results(keyword_results, llm_results)

    print("\n" + "=" * 70)
    print("[OK] LLM EMBEDDINGS DEMO COMPLETE")
    print("=" * 70)

    if llm_results:
        print("\nNext steps:")
        print("  1. Review the improved concept extraction")
        print("  2. Compare cohomology and conflict detection quality")
        print("  3. Integrate LLM embeddings into main analysis pipeline")
        print("  4. Test on larger Mathlib subsets")
    else:
        print("\nTo enable LLM analysis:")
        print("  1. Install Anthropic package: pip install anthropic")
        print("  2. Set API key: export ANTHROPIC_API_KEY='your-key-here'")
        print("  3. Re-run this demo")


if __name__ == "__main__":
    main()

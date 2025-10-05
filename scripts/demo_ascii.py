#!/usr/bin/env python3
"""
Minimal demo - no visualization dependencies.

Tests core graph extraction functionality.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from graph_extraction.lean_parser import LeanDefinition
from graph_extraction.dependency_graph import DependencyGraph


def create_demo_definitions():
    """Create a small set of demo definitions."""
    definitions = {}

    # Basic axioms
    definitions["Nat"] = LeanDefinition(
        name="Nat", kind="inductive", file_path="demo.lean", line_number=1,
        type_signature="inductive Nat", dependencies=set()
    )

    definitions["Prop"] = LeanDefinition(
        name="Prop", kind="axiom", file_path="demo.lean", line_number=2,
        type_signature="axiom Prop", dependencies=set()
    )

    # Definitions
    definitions["Nat.zero"] = LeanDefinition(
        name="Nat.zero", kind="def", file_path="demo.lean", line_number=5,
        type_signature="def Nat.zero : Nat", dependencies={"Nat"}
    )

    definitions["Nat.succ"] = LeanDefinition(
        name="Nat.succ", kind="def", file_path="demo.lean", line_number=6,
        type_signature="def Nat.succ : Nat -> Nat", dependencies={"Nat"}
    )

    definitions["Nat.add"] = LeanDefinition(
        name="Nat.add", kind="def", file_path="demo.lean", line_number=10,
        type_signature="def Nat.add : Nat -> Nat -> Nat",
        dependencies={"Nat", "Nat.zero", "Nat.succ"}
    )

    # Theorems
    definitions["Nat.add_zero"] = LeanDefinition(
        name="Nat.add_zero", kind="theorem", file_path="demo.lean", line_number=15,
        type_signature="theorem Nat.add_zero (n : Nat) : Nat.add n Nat.zero = n",
        dependencies={"Nat", "Nat.add", "Nat.zero"}
    )

    definitions["Nat.zero_add"] = LeanDefinition(
        name="Nat.zero_add", kind="theorem", file_path="demo.lean", line_number=20,
        type_signature="theorem Nat.zero_add (n : Nat) : Nat.add Nat.zero n = n",
        dependencies={"Nat", "Nat.add", "Nat.zero"}
    )

    definitions["Nat.add_comm"] = LeanDefinition(
        name="Nat.add_comm", kind="theorem", file_path="demo.lean", line_number=25,
        type_signature="theorem Nat.add_comm (n m : Nat) : Nat.add n m = Nat.add m n",
        dependencies={"Nat", "Nat.add", "Nat.add_zero", "Nat.zero_add"}
    )

    definitions["Nat.add_assoc"] = LeanDefinition(
        name="Nat.add_assoc", kind="theorem", file_path="demo.lean", line_number=30,
        type_signature="theorem Nat.add_assoc (a b c : Nat)",
        dependencies={"Nat", "Nat.add"}
    )

    definitions["Nat.add_group_like"] = LeanDefinition(
        name="Nat.add_group_like", kind="theorem", file_path="demo.lean", line_number=35,
        type_signature="theorem Nat.add_group_like",
        dependencies={"Nat", "Nat.add", "Nat.add_comm", "Nat.add_assoc"}
    )

    return definitions


def main():
    print("=" * 60)
    print("C^4 Minimal Demo: Core Functionality Test")
    print("=" * 60)
    print()

    # Create demo data
    print("Step 1: Creating demo definitions...")
    definitions = create_demo_definitions()
    print(f"  [OK] Created {len(definitions)} definitions")

    # Build graph
    print("\nStep 2: Building dependency graph...")
    graph = DependencyGraph()
    graph.build_from_definitions(definitions)

    # Statistics
    print("\nStep 3: Computing statistics...")
    stats = graph.get_statistics()

    print("\n" + "=" * 60)
    print("GRAPH STATISTICS")
    print("=" * 60)
    print(f"Nodes:                         {stats['num_nodes']}")
    print(f"Edges:                         {stats['num_edges']}")
    print(f"Is DAG:                        {stats['is_dag']}")
    print(f"Strongly Connected Components: {stats['num_strongly_connected_components']}")
    print(f"Weakly Connected Components:   {stats['num_weakly_connected_components']}")
    print(f"Average In-Degree:             {stats['avg_in_degree']:.2f}")
    print(f"Average Out-Degree:            {stats['avg_out_degree']:.2f}")
    print(f"Max In-Degree:                 {stats['max_in_degree']}")
    print(f"Max Out-Degree:                {stats['max_out_degree']}")

    print("\n" + "-" * 60)
    print("Kind Distribution:")
    print("-" * 60)
    for kind, count in sorted(stats['kind_distribution'].items(), key=lambda x: -x[1]):
        print(f"  {kind:15} {count:3}")

    print("\n" + "-" * 60)
    print("Top Dependencies (most used):")
    print("-" * 60)
    for i, (name, degree) in enumerate(stats['top_dependencies'][:10], 1):
        kind = graph.graph.nodes[name].get('kind', 'unknown')
        print(f"  {i:2}. {name:25} ({kind:10}) -> {degree} dependents")

    # Test graph queries
    print("\n" + "=" * 60)
    print("GRAPH QUERIES")
    print("=" * 60)

    test_node = "Nat.add_comm"
    print(f"\nDependencies of {test_node}:")
    predecessors = list(graph.graph.predecessors(test_node))
    for dep in predecessors:
        print(f"  - {dep}")

    print(f"\nDependents of {test_node} (what uses it):")
    successors = list(graph.graph.successors(test_node))
    for dep in successors:
        print(f"  - {dep}")

    # Save graph
    print("\n" + "=" * 60)
    print("SAVING GRAPH")
    print("=" * 60)

    output_dir = Path(__file__).parent.parent / 'data' / 'demo'
    output_dir.mkdir(parents=True, exist_ok=True)

    graph.save(output_dir / 'minimal_demo_graph')
    print(f"[OK] Saved graph to {output_dir}/minimal_demo_graph.pickle")

    print("\n" + "=" * 60)
    print("[OK] DEMO SUCCESSFUL!")
    print("=" * 60)
    print("\nCore functionality verified:")
    print("  [OK] LeanDefinition dataclass")
    print("  [OK] DependencyGraph construction")
    print("  [OK] Statistics computation")
    print("  [OK] Graph queries")
    print("  [OK] Serialization")

    print("\nNext steps:")
    print("  1. Install visualization: pip install matplotlib plotly")
    print("  2. Run full demo: python scripts/demo_simple.py")
    print("  3. Extract Mathlib: python scripts/extract_mathlib.py /path/to/mathlib")
    print("  4. Implement TReMA (Phase 1): Persistent homology analysis")


if __name__ == "__main__":
    main()

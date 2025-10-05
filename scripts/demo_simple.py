#!/usr/bin/env python3
"""
Simple demo showing C⁴ capabilities on a small example.

This creates a small synthetic Lean-like dependency graph and demonstrates:
1. Graph construction
2. Statistics computation
3. Visualization
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from graph_extraction.lean_parser import LeanDefinition
from graph_extraction.dependency_graph import DependencyGraph
from visualization.graph_viz import GraphVisualizer


def create_demo_definitions():
    """Create a small set of demo definitions."""
    definitions = {}

    # Basic axioms (no dependencies)
    definitions["Nat"] = LeanDefinition(
        name="Nat", kind="inductive", file_path="demo.lean", line_number=1,
        type_signature="inductive Nat", dependencies=set()
    )

    definitions["Prop"] = LeanDefinition(
        name="Prop", kind="axiom", file_path="demo.lean", line_number=2,
        type_signature="axiom Prop", dependencies=set()
    )

    # Basic definitions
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
        type_signature="theorem Nat.add_assoc (a b c : Nat) : Nat.add (Nat.add a b) c = Nat.add a (Nat.add b c)",
        dependencies={"Nat", "Nat.add"}
    )

    # More advanced theorem depending on multiple results
    definitions["Nat.add_group_like"] = LeanDefinition(
        name="Nat.add_group_like", kind="theorem", file_path="demo.lean", line_number=35,
        type_signature="theorem Nat.add_group_like",
        dependencies={"Nat", "Nat.add", "Nat.add_comm", "Nat.add_assoc"}
    )

    return definitions


def main():
    print("=" * 60)
    print("C⁴ Simple Demo: Dependency Graph Analysis")
    print("=" * 60)
    print()

    # Create demo data
    print("Creating demo definitions...")
    definitions = create_demo_definitions()
    print(f"  Created {len(definitions)} definitions")

    # Build graph
    print("\nBuilding dependency graph...")
    graph = DependencyGraph()
    graph.build_from_definitions(definitions)

    # Statistics
    print("\nComputing statistics...")
    stats = graph.get_statistics()

    print("\n" + "=" * 60)
    print("GRAPH STATISTICS")
    print("=" * 60)
    print(f"Nodes: {stats['num_nodes']}")
    print(f"Edges: {stats['num_edges']}")
    print(f"Is DAG: {stats['is_dag']}")
    print(f"Average In-Degree: {stats['avg_in_degree']:.2f}")
    print(f"Average Out-Degree: {stats['avg_out_degree']:.2f}")

    print("\nKind Distribution:")
    for kind, count in stats['kind_distribution'].items():
        print(f"  {kind}: {count}")

    print("\nTop Dependencies:")
    for name, degree in stats['top_dependencies']:
        print(f"  {name}: {degree} dependents")

    # Visualize
    print("\n" + "=" * 60)
    print("VISUALIZATION")
    print("=" * 60)

    visualizer = GraphVisualizer(graph.graph)

    # Create output directory
    output_dir = Path(__file__).parent.parent / 'data' / 'demo'
    output_dir.mkdir(parents=True, exist_ok=True)

    # Plot subgraph
    all_nodes = list(graph.graph.nodes())
    print(f"\nCreating static visualization...")
    visualizer.plot_subgraph(
        all_nodes,
        layout='hierarchical',
        save_path=str(output_dir / 'demo_graph.png')
    )

    print(f"Creating interactive visualization...")
    visualizer.plot_interactive_subgraph(
        all_nodes,
        save_path=str(output_dir / 'demo_graph.html')
    )

    print(f"\nVisualization saved to {output_dir}/")
    print(f"  - demo_graph.png (static)")
    print(f"  - demo_graph.html (interactive)")

    # Save graph
    print(f"\nSaving graph...")
    graph.save(output_dir / 'demo_graph')
    print(f"  Saved to {output_dir}/demo_graph.pickle")

    print("\n" + "=" * 60)
    print("✓ Demo complete!")
    print("=" * 60)
    print(f"\nNext steps:")
    print(f"  1. View interactive graph: open {output_dir}/demo_graph.html")
    print(f"  2. Run on real Mathlib: python scripts/extract_mathlib.py /path/to/mathlib")


if __name__ == "__main__":
    main()

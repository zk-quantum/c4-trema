#!/usr/bin/env python3
"""
Extract Mathlib dependency graph.

Usage:
    python scripts/extract_mathlib.py /path/to/mathlib --output data/mathlib_graph.pickle

This script:
1. Parses all Lean files in Mathlib
2. Extracts definitions, theorems, lemmas
3. Builds dependency graph
4. Saves graph and statistics
"""

import argparse
from pathlib import Path
import sys
import json

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from graph_extraction.lean_parser import LeanParser
from graph_extraction.dependency_graph import DependencyGraph


def main():
    parser = argparse.ArgumentParser(description='Extract Mathlib dependency graph')

    parser.add_argument('mathlib_path', type=Path,
                       help='Path to Mathlib directory')
    parser.add_argument('--output', type=Path, default=Path('data/mathlib_graph'),
                       help='Output path (without extension)')
    parser.add_argument('--pattern', type=str, default='**/*.lean',
                       help='Glob pattern for Lean files')
    parser.add_argument('--limit', type=int, default=None,
                       help='Limit number of files to parse (for testing)')

    args = parser.parse_args()

    # Validate input
    if not args.mathlib_path.exists():
        print(f"Error: Mathlib path does not exist: {args.mathlib_path}")
        sys.exit(1)

    # Create output directory
    args.output.parent.mkdir(parents=True, exist_ok=True)

    print(f"Extracting Mathlib from: {args.mathlib_path}")
    print(f"Output: {args.output}")
    print()

    # Parse Lean files
    print("Step 1: Parsing Lean files...")
    lean_parser = LeanParser(args.mathlib_path)

    if args.limit:
        print(f"  Limited to first {args.limit} files")
        lean_files = list(args.mathlib_path.glob(args.pattern))[:args.limit]
        for file_path in lean_files:
            lean_parser.parse_file(file_path)
    else:
        lean_parser.parse_directory(args.mathlib_path, args.pattern)

    # Save definitions
    definitions_path = args.output.parent / f"{args.output.stem}_definitions.json"
    lean_parser.save_definitions(definitions_path)

    # Build dependency graph
    print("\nStep 2: Building dependency graph...")
    dep_graph = DependencyGraph()
    dep_graph.build_from_definitions(lean_parser.definitions)

    # Compute statistics
    print("\nStep 3: Computing statistics...")
    stats = dep_graph.get_statistics()

    print("\nGraph Statistics:")
    print(f"  Nodes: {stats['num_nodes']}")
    print(f"  Edges: {stats['num_edges']}")
    print(f"  Is DAG: {stats['is_dag']}")
    print(f"  Strongly Connected Components: {stats['num_strongly_connected_components']}")
    print(f"  Weakly Connected Components: {stats['num_weakly_connected_components']}")

    if stats['num_nodes'] > 0:
        print(f"  Avg In-Degree: {stats['avg_in_degree']:.2f}")
        print(f"  Avg Out-Degree: {stats['avg_out_degree']:.2f}")
        print(f"  Max In-Degree: {stats['max_in_degree']}")
        print(f"  Max Out-Degree: {stats['max_out_degree']}")

    print("\nKind Distribution:")
    for kind, count in sorted(stats['kind_distribution'].items(), key=lambda x: -x[1]):
        print(f"  {kind}: {count}")

    print("\nTop Dependencies (most used):")
    for name, degree in stats['top_dependencies'][:10]:
        kind = dep_graph.graph.nodes[name].get('kind', 'unknown')
        print(f"  {name} ({kind}): {degree} dependents")

    # Find cycles
    if not stats['is_dag']:
        print("\nFinding cycles...")
        cycles = dep_graph.find_cycles()
        print(f"  Found {len(cycles)} cycles")
        if cycles:
            print(f"  Example cycle: {cycles[0]}")

    # Save statistics
    stats_path = args.output.parent / f"{args.output.stem}_stats.json"
    with open(stats_path, 'w') as f:
        # Convert tuples to lists for JSON serialization
        json_stats = stats.copy()
        json_stats['top_dependencies'] = [[name, deg] for name, deg in stats['top_dependencies']]
        json.dump(json_stats, f, indent=2)
    print(f"\nSaved statistics to {stats_path}")

    # Save graph
    print("\nStep 4: Saving graph...")
    dep_graph.save(args.output)

    print("\n✓ Extraction complete!")
    print(f"  Definitions: {definitions_path}")
    print(f"  Graph: {args.output}.pickle")
    print(f"  Statistics: {stats_path}")


if __name__ == "__main__":
    main()

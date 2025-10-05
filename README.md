# C^4-TReMA: Topological and Cohomological Code Analysis

**Crystalline Cohomology for Code Comprehension (C^4)** and **Topological Refinement of Mathlib Abstraction (TReMA)**

A revolutionary dual-method system for analyzing mathematical library code using advanced topological and cohomological techniques.

## Overview

This project implements two complementary approaches to code quality analysis:

1. **TReMA (Phase 1)**: Persistent homology for structural analysis
2. **C^4 (Phase 2)**: Sheaf cohomology for semantic analysis

Together, they provide unprecedented insight into both the architectural patterns and conceptual consistency of mathematical libraries.

## Quick Start

### Run Demos

```bash
# Phase 0: Generate demo graph
python scripts/demo_ascii.py

# Phase 1: Structural analysis (TReMA)
python scripts/demo_trema.py

# Phase 2: Semantic analysis (C^4)
python scripts/demo_c4.py
```

## What is TReMA?

**Topological Refinement of Mathlib Abstraction** uses persistent homology to analyze the structural complexity of dependency graphs.

### Key Features
- **H₀ (Connected Components)**: Measures fragmentation
- **H₁ (Loops/Cycles)**: Detects circular dependencies
- **H₂ (Voids)**: Indicates abstraction layers
- **Multiple Filtrations**: Degree, depth, betweenness, PageRank
- **Complexity Metrics**: Quantitative assessment of architectural complexity

## What is C^4?

**Crystalline Cohomology for Code Comprehension** uses sheaf cohomology to detect semantic inconsistencies and conceptual conflicts.

### Key Features
- **H⁰ (Global Sections)**: Tests for globally consistent semantics
- **H¹ (Obstructions)**: Identifies semantic conflicts
- **Conflict Classification**: 5 types (concept mismatch, axiom inconsistency, circular dependency, abstraction leak, type inconsistency)
- **Conceptual Debt Scoring**: Quantitative quality metrics (0-1 scale)
- **Refactoring Recommendations**: Actionable fixes for detected issues

## Project Status

### Phase 0: Foundation ✓ COMPLETE
- Lean 4 parser
- Dependency graph extraction
- Graph visualization

### Phase 1: TReMA ✓ COMPLETE
- Multiple filtration strategies
- Persistent homology (with/without Gudhi)
- Topological feature analysis
- Complexity scoring

### Phase 2: C^4 ✓ COMPLETE
- Semantic embedding extraction
- Sheaf construction with restriction maps
- Čech cohomology computation
- Conflict detection and classification
- Conceptual debt analysis
- Refactoring recommendations

### Phase 3: Production (Planned)
- Real Mathlib integration
- Performance optimization
- LLM-based embeddings
- Automated refactoring
- IDE integration

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt
```

## Project Structure

```
c4-trema/
├── src/
│   ├── graph_extraction/
│   │   ├── lean_parser.py         # Lean 4 file parsing
│   │   ├── dependency_graph.py    # Graph construction
│   │   └── graph_viz.py           # Visualization
│   ├── topology/
│   │   ├── filtration.py          # Graph filtrations
│   │   ├── homology.py            # Persistent homology
│   │   └── features.py            # Topological features
│   └── sheaf/
│       ├── embeddings.py          # Semantic embeddings
│       ├── semantic_sheaf.py      # Sheaf construction
│       ├── cohomology.py          # Čech cohomology
│       └── conflicts.py           # Conflict detection
├── scripts/
│   ├── demo_ascii.py              # Phase 0 demo
│   ├── demo_trema.py              # Phase 1 demo
│   └── demo_c4.py                 # Phase 2 demo
├── data/
│   └── demo/
│       ├── minimal_demo_graph.pickle
│       ├── c4_analysis.json
│       └── c4_report.txt
├── PHASE_1_COMPLETE.md            # TReMA completion report
├── PHASE_2_COMPLETE.md            # C^4 completion report
└── README.md                      # This file
```

## Example Output

### TReMA Analysis
```
PERSISTENT HOMOLOGY ANALYSIS
============================

DEGREE Filtration:
  H0 features: 4  (connected components)
  H1 features: 1  (loops/cycles detected)
  H2 features: 0  (no higher-dimensional voids)

  H1 mean persistence: 3.000
  H1 max persistence:  3.000

Circular Dependencies Detected:
  - Persistence: 3.00, Severity: high

Overall Complexity Score: 0.10
```

### C^4 Analysis
```
SHEAF COHOMOLOGY ANALYSIS
=========================

Betti Numbers:
  beta^0 (global sections): 0
  beta^1 (obstructions):    21

Global Consistency: NO
  No global sections exist - there are semantic conflicts
  preventing a consistent interpretation across the graph.

Conceptual Debt Score: 0.97
Total Conflicts: 21

Recommended Actions:
  1. ABSTRACTION_LEAK (severity: 0.66)
     Fix: Introduce an abstraction layer that explicitly
          handles the semantic transformation.
```

## Technical Details

### Dependencies
- **Python**: 3.12+ (uses dataclasses, type annotations)
- **NetworkX**: Graph algorithms and data structures
- **NumPy**: Numerical operations for embeddings
- **Gudhi** (optional): Full persistent homology computation

### Performance
- **TReMA**: Handles graphs up to ~1000 nodes efficiently
- **C^4**: Semantic analysis scales to ~500 nodes
- **Optimization**: Caching, parallel computation, sparse matrices

## References

- Persistent Homology: Ghrist, Edelsbrunner, Carlsson
- Sheaf Theory on Graphs: Curry, Ghrist
- Lean 4 & Mathlib: leanprover.github.io
- Topological Data Analysis: Gudhi library

## Acknowledgments

- Lean community for Mathlib
- NetworkX developers
- Gudhi team for topological data analysis
- Mathematical foundations from algebraic topology

## License

MIT

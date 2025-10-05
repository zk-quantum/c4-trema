# C⁴ Setup Guide

## Prerequisites

1. **Python 3.9+**
2. **Lean 4** (optional, only needed for parsing real Mathlib)
3. **Git**

## Installation

### 1. Clone or navigate to C⁴ directory

```bash
cd c4-trema
```

### 2. Create virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Quick Start: Demo

Run the simple demo on synthetic data:

```bash
python scripts/demo_simple.py
```

This will:
- Create a small dependency graph
- Compute statistics
- Generate visualizations in `data/demo/`

## Working with Mathlib

### Option 1: Clone Mathlib4

```bash
# Clone Mathlib4
git clone https://github.com/leanprover-community/mathlib4
cd mathlib4

# Note the path
pwd
```

### Option 2: Use existing Mathlib installation

If you already have Lean 4 and Mathlib installed, note the path to your Mathlib directory.

### Extract Mathlib Graph

```bash
# Full extraction (may take 10-30 minutes)
python scripts/extract_mathlib.py /path/to/mathlib4 --output data/mathlib_graph

# Limited extraction (for testing)
python scripts/extract_mathlib.py /path/to/mathlib4 --output data/mathlib_small --limit 100
```

This will create:
- `data/mathlib_graph_definitions.json` - All extracted definitions
- `data/mathlib_graph.pickle` - NetworkX graph
- `data/mathlib_graph_stats.json` - Statistics

## Project Structure

```
c4-trema/
├── src/                  # Source code
│   ├── graph_extraction/ # Lean parsing and graph building
│   ├── topology/         # TReMA (persistent homology) [TODO]
│   ├── sheaf/            # Sheaf cohomology [TODO]
│   └── visualization/    # Plotting and visualization
├── scripts/              # Executable scripts
│   ├── demo_simple.py    # Quick demo
│   └── extract_mathlib.py # Full Mathlib extraction
├── data/                 # Extracted data and graphs
├── notebooks/            # Jupyter notebooks for analysis
├── tests/                # Test suite
└── docs/                 # Documentation
```

## Next Steps

1. **Run demo**: `python scripts/demo_simple.py`
2. **Extract Mathlib**: `python scripts/extract_mathlib.py /path/to/mathlib4`
3. **Analyze in Jupyter**: Launch Jupyter and explore `notebooks/`
4. **Implement TReMA**: Begin Phase 1 (persistent homology)

## Troubleshooting

### Graphviz not found

The hierarchical layout requires Graphviz:

```bash
# Windows (using chocolatey)
choco install graphviz

# Ubuntu/Debian
sudo apt-get install graphviz

# Mac
brew install graphviz
```

Then reinstall Python bindings:

```bash
pip install --upgrade pygraphviz
```

### Import errors

Make sure you're in the virtual environment:

```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### Lean 4 parsing errors

The current parser is regex-based and simplified. For production use, we may need to:
- Use Lean 4's built-in export format
- Integrate with Lean's meta-programming facilities
- Use a proper Lean AST parser

## Development

### Running tests

```bash
pytest tests/
```

### Code formatting

```bash
black src/ scripts/ tests/
```

### Type checking

```bash
mypy src/
```

## Resources

- [Lean 4 Documentation](https://leanprover.github.io/lean4/doc/)
- [Mathlib4](https://github.com/leanprover-community/mathlib4)
- [NetworkX](https://networkx.org/)
- [Gudhi (TDA)](https://gudhi.inria.fr/)

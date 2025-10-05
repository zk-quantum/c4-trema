"""
Lean 4 parser for extracting definitions, theorems, and dependencies.

This module provides functionality to parse Lean 4 source files and extract
their mathematical structure.
"""

import re
from pathlib import Path
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass
import json


@dataclass
class LeanDefinition:
    """Represents a Lean definition, theorem, or lemma."""
    name: str
    kind: str  # "def", "theorem", "lemma", "axiom", "inductive", etc.
    file_path: str
    line_number: int
    type_signature: Optional[str] = None
    dependencies: Set[str] = None
    docstring: Optional[str] = None

    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = set()

    def to_dict(self):
        """Convert to dictionary for serialization."""
        return {
            "name": self.name,
            "kind": self.kind,
            "file_path": self.file_path,
            "line_number": self.line_number,
            "type_signature": self.type_signature,
            "dependencies": list(self.dependencies),
            "docstring": self.docstring
        }


class LeanParser:
    """Parse Lean 4 files to extract mathematical structure."""

    # Regex patterns for Lean 4 syntax
    DEFINITION_PATTERN = re.compile(
        r'^\s*(def|theorem|lemma|axiom|example|instance|inductive|structure|class)\s+(\w+(?:\.\w+)*)'
    )

    IMPORT_PATTERN = re.compile(r'^\s*import\s+([\w\.]+)')

    DEPENDENCY_PATTERN = re.compile(r'\b([A-Z]\w*(?:\.\w+)*)\b')

    DOCSTRING_PATTERN = re.compile(r'/--\s*(.*?)\s*-/', re.DOTALL)

    def __init__(self, mathlib_root: Optional[Path] = None):
        """
        Initialize the Lean parser.

        Args:
            mathlib_root: Path to Mathlib root directory (optional)
        """
        self.mathlib_root = mathlib_root
        self.definitions: Dict[str, LeanDefinition] = {}
        self.file_imports: Dict[str, List[str]] = {}

    def parse_file(self, file_path: Path) -> List[LeanDefinition]:
        """
        Parse a single Lean file.

        Args:
            file_path: Path to the Lean file

        Returns:
            List of definitions found in the file
        """
        definitions = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            current_docstring = None

            for line_num, line in enumerate(lines, 1):
                # Check for docstrings
                docstring_match = self.DOCSTRING_PATTERN.search(line)
                if docstring_match:
                    current_docstring = docstring_match.group(1).strip()
                    continue

                # Check for definitions
                def_match = self.DEFINITION_PATTERN.match(line)
                if def_match:
                    kind = def_match.group(1)
                    name = def_match.group(2)

                    # Extract type signature (simplified - just grab the line for now)
                    type_sig = line.strip()

                    # Extract dependencies (simplified - identifiers starting with capital)
                    dependencies = set()
                    for match in self.DEPENDENCY_PATTERN.finditer(line):
                        dep = match.group(1)
                        if dep != name:  # Don't include self-reference
                            dependencies.add(dep)

                    definition = LeanDefinition(
                        name=name,
                        kind=kind,
                        file_path=str(file_path),
                        line_number=line_num,
                        type_signature=type_sig,
                        dependencies=dependencies,
                        docstring=current_docstring
                    )

                    definitions.append(definition)
                    self.definitions[name] = definition
                    current_docstring = None

                # Check for imports
                import_match = self.IMPORT_PATTERN.match(line)
                if import_match:
                    module = import_match.group(1)
                    if str(file_path) not in self.file_imports:
                        self.file_imports[str(file_path)] = []
                    self.file_imports[str(file_path)].append(module)

        except Exception as e:
            print(f"Error parsing {file_path}: {e}")

        return definitions

    def parse_directory(self, directory: Path, pattern: str = "**/*.lean") -> Dict[str, LeanDefinition]:
        """
        Parse all Lean files in a directory recursively.

        Args:
            directory: Root directory to search
            pattern: Glob pattern for Lean files

        Returns:
            Dictionary mapping definition names to LeanDefinition objects
        """
        lean_files = list(directory.glob(pattern))
        print(f"Found {len(lean_files)} Lean files in {directory}")

        for i, file_path in enumerate(lean_files):
            if i % 100 == 0:
                print(f"Parsing file {i}/{len(lean_files)}: {file_path.name}")
            self.parse_file(file_path)

        print(f"Extracted {len(self.definitions)} definitions")
        return self.definitions

    def save_definitions(self, output_path: Path):
        """
        Save extracted definitions to JSON file.

        Args:
            output_path: Path to output JSON file
        """
        data = {
            "definitions": {name: defn.to_dict() for name, defn in self.definitions.items()},
            "file_imports": self.file_imports,
            "total_definitions": len(self.definitions)
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

        print(f"Saved {len(self.definitions)} definitions to {output_path}")

    def load_definitions(self, input_path: Path):
        """
        Load definitions from JSON file.

        Args:
            input_path: Path to input JSON file
        """
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.definitions = {}
        for name, defn_dict in data["definitions"].items():
            defn = LeanDefinition(
                name=defn_dict["name"],
                kind=defn_dict["kind"],
                file_path=defn_dict["file_path"],
                line_number=defn_dict["line_number"],
                type_signature=defn_dict["type_signature"],
                dependencies=set(defn_dict["dependencies"]),
                docstring=defn_dict.get("docstring")
            )
            self.definitions[name] = defn

        self.file_imports = data.get("file_imports", {})
        print(f"Loaded {len(self.definitions)} definitions from {input_path}")


if __name__ == "__main__":
    # Example usage
    parser = LeanParser()

    # For testing, try parsing a single Lean file if provided
    import sys
    if len(sys.argv) > 1:
        test_file = Path(sys.argv[1])
        if test_file.exists():
            definitions = parser.parse_file(test_file)
            print(f"Found {len(definitions)} definitions:")
            for defn in definitions[:10]:  # Print first 10
                print(f"  {defn.kind} {defn.name}: {defn.type_signature}")

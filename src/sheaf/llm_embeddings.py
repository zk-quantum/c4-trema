"""
LLM-based semantic embedding extraction.

Uses language models to extract rich semantic representations from
mathematical definitions, dramatically improving upon keyword-based
approaches.

This module provides:
- Claude API integration for semantic analysis
- Rich concept extraction beyond keyword matching
- Abstraction level detection
- Relationship identification between concepts
"""

import numpy as np
from typing import Dict, List, Optional, Set
from dataclasses import dataclass
import json
import os

from .embeddings import SemanticVector

# Try to import anthropic, fall back gracefully
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
    print("Warning: anthropic package not installed. LLM embeddings unavailable.")
    print("Install with: pip install anthropic")


@dataclass
class LLMSemanticAnalysis:
    """
    Rich semantic analysis from LLM.

    Attributes:
        concepts: Mathematical concepts present
        abstraction_level: How abstract vs concrete (0-1)
        relationships: Relationships to other concepts
        semantic_role: Role in mathematical hierarchy
        axioms_used: Foundational axioms or principles
        complexity: Conceptual complexity (0-1)
    """
    concepts: Set[str]
    abstraction_level: float
    relationships: Dict[str, str]  # concept -> relationship type
    semantic_role: str
    axioms_used: Set[str]
    complexity: float

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            'concepts': list(self.concepts),
            'abstraction_level': self.abstraction_level,
            'relationships': self.relationships,
            'semantic_role': self.semantic_role,
            'axioms_used': list(self.axioms_used),
            'complexity': self.complexity
        }


class LLMEmbedder:
    """
    LLM-based semantic embedding extractor.

    Uses Claude to analyze mathematical definitions and extract
    rich semantic information that goes far beyond keyword matching.
    """

    # Semantic analysis prompt
    ANALYSIS_PROMPT = """You are a mathematical concept analyzer. Analyze the following mathematical definition and extract semantic information.

Definition:
Name: {name}
Kind: {kind}
Type Signature: {type_sig}
{docstring_section}

Provide a JSON analysis with:
1. concepts: List of mathematical concepts present (e.g., ["group", "algebra", "topology"])
2. abstraction_level: Float 0-1 (0=concrete instance like "integers", 1=abstract concept like "category")
3. relationships: Dict mapping related concepts to relationship types (e.g., {{"ring": "extends", "field": "generalizes"}})
4. semantic_role: One of ["axiom", "definition", "theorem", "construction", "instance"]
5. axioms_used: List of foundational axioms or principles used
6. complexity: Float 0-1 indicating conceptual complexity

Be precise and focus on mathematical semantics. Extract concepts even if not explicitly named (e.g., "AddGroup" involves "group" concept).

Return ONLY the JSON object, no additional text."""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-20250514"):
        """
        Initialize LLM embedder.

        Args:
            api_key: Anthropic API key (or use ANTHROPIC_API_KEY env var)
            model: Claude model to use
        """
        if not ANTHROPIC_AVAILABLE:
            raise ImportError("anthropic package required for LLM embeddings")

        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("API key required: set ANTHROPIC_API_KEY or pass api_key")

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
        self.cache = {}  # Cache analyses to avoid redundant API calls

    def analyze_definition(self, name: str, kind: str,
                          type_sig: Optional[str] = None,
                          docstring: Optional[str] = None) -> LLMSemanticAnalysis:
        """
        Analyze a definition using Claude.

        Args:
            name: Definition name
            kind: Definition kind (class, def, theorem, etc.)
            type_sig: Type signature
            docstring: Optional docstring

        Returns:
            LLM semantic analysis
        """
        # Check cache
        cache_key = (name, kind, type_sig or "", docstring or "")
        if cache_key in self.cache:
            return self.cache[cache_key]

        # Build prompt
        docstring_section = ""
        if docstring:
            docstring_section = f"Documentation: {docstring}"

        prompt = self.ANALYSIS_PROMPT.format(
            name=name,
            kind=kind,
            type_sig=type_sig or "Not available",
            docstring_section=docstring_section
        )

        # Call Claude
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Parse response
            content = response.content[0].text.strip()

            # Extract JSON (handle markdown code blocks)
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            data = json.loads(content)

            # Build analysis
            analysis = LLMSemanticAnalysis(
                concepts=set(data.get('concepts', [])),
                abstraction_level=float(data.get('abstraction_level', 0.5)),
                relationships=data.get('relationships', {}),
                semantic_role=data.get('semantic_role', 'definition'),
                axioms_used=set(data.get('axioms_used', [])),
                complexity=float(data.get('complexity', 0.5))
            )

            # Cache result
            self.cache[cache_key] = analysis

            return analysis

        except Exception as e:
            print(f"Warning: LLM analysis failed for {name}: {e}")
            # Return default analysis
            return LLMSemanticAnalysis(
                concepts={name.lower()},
                abstraction_level=0.5,
                relationships={},
                semantic_role='definition',
                axioms_used=set(),
                complexity=0.5
            )

    def to_semantic_vector(self, analysis: LLMSemanticAnalysis,
                          embedding_dim: int = 128) -> SemanticVector:
        """
        Convert LLM analysis to semantic vector.

        Args:
            analysis: LLM semantic analysis
            embedding_dim: Dimension of embedding vector

        Returns:
            Semantic vector compatible with sheaf cohomology
        """
        # Create vector combining multiple semantic dimensions
        vector = np.zeros(embedding_dim)

        # Dimension 0-31: Concept presence (one-hot encoding)
        concept_list = sorted(analysis.concepts)
        for i, concept in enumerate(concept_list[:32]):
            if i < embedding_dim:
                vector[i] = 1.0

        # Dimension 32: Abstraction level
        if embedding_dim > 32:
            vector[32] = analysis.abstraction_level

        # Dimension 33: Complexity
        if embedding_dim > 33:
            vector[33] = analysis.complexity

        # Dimension 34-49: Relationship types (binary encoding)
        if embedding_dim > 34:
            relationship_types = ['extends', 'generalizes', 'specializes',
                                'uses', 'implements', 'equivalent']
            for i, rel_type in enumerate(relationship_types):
                if 34 + i < embedding_dim:
                    has_rel = any(rel == rel_type for rel in analysis.relationships.values())
                    vector[34 + i] = 1.0 if has_rel else 0.0

        # Dimension 50-81: Axiom presence
        if embedding_dim > 50:
            axiom_list = sorted(analysis.axioms_used)
            for i, axiom in enumerate(axiom_list[:32]):
                if 50 + i < embedding_dim:
                    vector[50 + i] = 1.0

        # Dimension 82-127: Random features for uniqueness
        if embedding_dim > 82:
            np.random.seed(hash(str(sorted(analysis.concepts))) % (2**32))
            vector[82:] = np.random.normal(0, 0.1, embedding_dim - 82)

        # Normalize
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm

        # Create metadata
        metadata = {
            'abstraction_level': analysis.abstraction_level,
            'semantic_role': analysis.semantic_role,
            'complexity': analysis.complexity,
            'relationships': analysis.relationships
        }

        return SemanticVector(
            vector=vector,
            concepts=analysis.concepts,
            axioms=analysis.axioms_used,
            metadata=metadata
        )

    def embed_definition(self, name: str, kind: str,
                        type_sig: Optional[str] = None,
                        docstring: Optional[str] = None,
                        embedding_dim: int = 128) -> SemanticVector:
        """
        Create LLM-based semantic embedding for a definition.

        Args:
            name: Definition name
            kind: Definition kind
            type_sig: Type signature
            docstring: Optional docstring
            embedding_dim: Embedding dimension

        Returns:
            Semantic vector
        """
        analysis = self.analyze_definition(name, kind, type_sig, docstring)
        return self.to_semantic_vector(analysis, embedding_dim)

    def embed_graph(self, graph, embedding_dim: int = 128) -> Dict[str, SemanticVector]:
        """
        Embed all nodes in a graph using LLM.

        Args:
            graph: NetworkX graph with node attributes
            embedding_dim: Embedding dimension

        Returns:
            Dictionary mapping node names to semantic vectors
        """
        embeddings = {}

        total = graph.number_of_nodes()
        print(f"Analyzing {total} definitions with Claude...")

        for i, node in enumerate(graph.nodes(), 1):
            attrs = graph.nodes[node]

            # Show progress
            if i % 5 == 0 or i == total:
                print(f"  Progress: {i}/{total} definitions analyzed")

            embedding = self.embed_definition(
                name=node,
                kind=attrs.get('kind', 'unknown'),
                type_sig=attrs.get('type_sig'),
                docstring=attrs.get('docstring'),
                embedding_dim=embedding_dim
            )

            embeddings[node] = embedding

        print(f"  Completed: {total} LLM-based embeddings created")
        return embeddings

    def save_cache(self, filepath: str):
        """Save analysis cache to file."""
        cache_data = {
            str(k): v.to_dict()
            for k, v in self.cache.items()
        }

        with open(filepath, 'w') as f:
            json.dump(cache_data, f, indent=2)

        print(f"Saved LLM cache to: {filepath}")

    def load_cache(self, filepath: str):
        """Load analysis cache from file."""
        with open(filepath, 'r') as f:
            cache_data = json.load(f)

        for k_str, v_dict in cache_data.items():
            # Reconstruct key (simplified - won't perfectly match tuples)
            # This is a best-effort cache restoration
            analysis = LLMSemanticAnalysis(
                concepts=set(v_dict['concepts']),
                abstraction_level=v_dict['abstraction_level'],
                relationships=v_dict['relationships'],
                semantic_role=v_dict['semantic_role'],
                axioms_used=set(v_dict['axioms_used']),
                complexity=v_dict['complexity']
            )
            # Store with string key (simplified caching)
            self.cache[k_str] = analysis

        print(f"Loaded {len(self.cache)} cached analyses")


if __name__ == "__main__":
    print("LLM Embeddings module loaded")
    print(f"Anthropic available: {ANTHROPIC_AVAILABLE}")

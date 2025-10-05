"""
Semantic embedding extraction for mathematical definitions.

Extracts semantic representations from:
- Type signatures
- Definition text
- Docstrings
- Axiomatic dependencies
"""

import numpy as np
from typing import Dict, List, Optional, Set
from dataclasses import dataclass
import re
import networkx as nx


@dataclass
class SemanticVector:
    """
    A semantic vector representing the meaning of a definition.

    Attributes:
        vector: Numerical embedding
        concepts: Set of mathematical concepts present
        axioms: Set of foundational axioms used
        metadata: Additional metadata
    """
    vector: np.ndarray
    concepts: Set[str]
    axioms: Set[str]
    metadata: Dict

    def similarity(self, other: 'SemanticVector') -> float:
        """
        Compute semantic similarity with another vector.

        Args:
            other: Another semantic vector

        Returns:
            Similarity score (0-1)
        """
        # Cosine similarity of vectors
        vec_sim = np.dot(self.vector, other.vector) / (
            np.linalg.norm(self.vector) * np.linalg.norm(other.vector) + 1e-10
        )

        # Jaccard similarity of concepts
        if self.concepts or other.concepts:
            concept_sim = len(self.concepts & other.concepts) / len(
                self.concepts | other.concepts
            )
        else:
            concept_sim = 0.0

        # Weighted combination
        return 0.7 * vec_sim + 0.3 * concept_sim


class SemanticEmbedding:
    """
    Extract semantic embeddings from Lean definitions.

    Multiple strategies for embedding:
    1. Type-based: From type signatures
    2. Concept-based: From mathematical concepts
    3. Axiom-based: From foundational dependencies
    4. LLM-based: Using language models (optional)
    """

    # Mathematical concepts vocabulary
    MATH_CONCEPTS = {
        # Algebra
        'group', 'ring', 'field', 'module', 'algebra',
        'homomorphism', 'isomorphism', 'automorphism',
        'commutative', 'associative', 'distributive',

        # Topology
        'topology', 'open', 'closed', 'compact', 'connected',
        'continuous', 'homeomorphism', 'metric', 'space',

        # Analysis
        'limit', 'continuous', 'differentiable', 'integral',
        'convergent', 'bounded', 'complete', 'measure',

        # Logic
        'proposition', 'proof', 'theorem', 'lemma', 'axiom',
        'exists', 'forall', 'implies', 'iff', 'not',

        # Set theory
        'set', 'subset', 'union', 'intersection', 'complement',
        'function', 'injection', 'surjection', 'bijection',

        # Order theory
        'order', 'partial', 'total', 'lattice', 'supremum',
        'infimum', 'maximal', 'minimal', 'chain',

        # Category theory
        'category', 'functor', 'morphism', 'object',
        'natural', 'transformation', 'limit', 'colimit',
    }

    def __init__(self, embedding_dim: int = 128):
        """
        Initialize semantic embedding extractor.

        Args:
            embedding_dim: Dimension of embedding vectors
        """
        self.embedding_dim = embedding_dim
        self.concept_to_idx = {
            concept: i for i, concept in enumerate(sorted(self.MATH_CONCEPTS))
        }

    def extract_concepts(self, text: str) -> Set[str]:
        """
        Extract mathematical concepts from text.

        Args:
            text: Text to analyze (type signature, docstring, etc.)

        Returns:
            Set of concepts found
        """
        text_lower = text.lower()
        concepts = set()

        for concept in self.MATH_CONCEPTS:
            if re.search(r'\b' + concept + r'\b', text_lower):
                concepts.add(concept)

        return concepts

    def type_to_vector(self, type_signature: Optional[str]) -> np.ndarray:
        """
        Convert type signature to vector.

        Uses one-hot encoding of detected concepts.

        Args:
            type_signature: Lean type signature

        Returns:
            Embedding vector
        """
        vector = np.zeros(self.embedding_dim)

        if not type_signature:
            return vector

        # Extract concepts from type
        concepts = self.extract_concepts(type_signature)

        # Set corresponding dimensions to 1
        for concept in concepts:
            if concept in self.concept_to_idx:
                idx = self.concept_to_idx[concept]
                if idx < self.embedding_dim:
                    vector[idx] = 1.0

        # Add some random noise to break ties
        vector += np.random.normal(0, 0.01, self.embedding_dim)

        # Normalize
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm

        return vector

    def extract_axioms(self, graph: nx.DiGraph, node: str,
                      max_depth: int = 3) -> Set[str]:
        """
        Extract foundational axioms used by a definition.

        Args:
            graph: Dependency graph
            node: Node to analyze
            max_depth: Maximum depth to traverse

        Returns:
            Set of axiom names
        """
        axioms = set()

        # BFS to find axioms
        if node not in graph:
            return axioms

        visited = {node}
        queue = [(node, 0)]

        while queue:
            current, depth = queue.pop(0)

            if depth >= max_depth:
                continue

            # Check if this is an axiom
            kind = graph.nodes[current].get('kind', '')
            if kind in ['axiom', 'inductive']:
                axioms.add(current)

            # Add predecessors (dependencies)
            for pred in graph.predecessors(current):
                if pred not in visited:
                    visited.add(pred)
                    queue.append((pred, depth + 1))

        return axioms

    def embed_definition(self, graph: nx.DiGraph, node: str) -> SemanticVector:
        """
        Create semantic embedding for a definition.

        Args:
            graph: Dependency graph
            node: Node to embed

        Returns:
            Semantic vector
        """
        # Get node attributes
        attrs = graph.nodes[node]
        type_sig = attrs.get('type_sig', '')
        docstring = attrs.get('docstring', '')

        # Extract concepts
        concepts = self.extract_concepts(str(type_sig) + ' ' + str(docstring))

        # Extract axioms
        axioms = self.extract_axioms(graph, node)

        # Create vector from type signature
        vector = self.type_to_vector(type_sig)

        # Add axiom information
        for axiom in axioms:
            axiom_concepts = self.extract_concepts(axiom)
            for concept in axiom_concepts:
                if concept in self.concept_to_idx:
                    idx = self.concept_to_idx[concept]
                    if idx < self.embedding_dim:
                        vector[idx] += 0.5

        # Normalize
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm

        metadata = {
            'kind': attrs.get('kind', 'unknown'),
            'file': attrs.get('file', ''),
            'in_degree': graph.in_degree(node),
            'out_degree': graph.out_degree(node)
        }

        return SemanticVector(
            vector=vector,
            concepts=concepts,
            axioms=axioms,
            metadata=metadata
        )

    def embed_graph(self, graph: nx.DiGraph) -> Dict[str, SemanticVector]:
        """
        Embed all nodes in a graph.

        Args:
            graph: Dependency graph

        Returns:
            Dictionary mapping node names to semantic vectors
        """
        embeddings = {}

        for node in graph.nodes():
            embeddings[node] = self.embed_definition(graph, node)

        return embeddings


if __name__ == "__main__":
    print("SemanticEmbedding module loaded")
    print(f"Concept vocabulary size: {len(SemanticEmbedding.MATH_CONCEPTS)}")

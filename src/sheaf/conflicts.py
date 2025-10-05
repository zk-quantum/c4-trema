"""
Semantic conflict detection and analysis.

Interprets sheaf cohomology results to identify and explain
semantic inconsistencies in dependency graphs.
"""

import numpy as np
import networkx as nx
from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from enum import Enum

from .semantic_sheaf import SemanticSheaf
from .cohomology import SheafCohomology, Cocycle
from .embeddings import SemanticVector


class ConflictType(Enum):
    """Types of semantic conflicts."""
    CONCEPT_MISMATCH = "concept_mismatch"
    AXIOM_INCONSISTENCY = "axiom_inconsistency"
    CIRCULAR_DEPENDENCY = "circular_dependency"
    ABSTRACTION_LEAK = "abstraction_leak"
    TYPE_INCONSISTENCY = "type_inconsistency"
    NOTATION_MISMATCH = "notation_mismatch"
    AXIOM_GAP = "axiom_gap"


@dataclass
class SemanticConflict:
    """
    A detected semantic conflict.

    Attributes:
        conflict_type: Type of conflict
        severity: Severity score (0-1)
        affected_nodes: Nodes involved in the conflict
        affected_edges: Edges involved in the conflict
        description: Human-readable description
        suggested_fix: Suggested resolution
        cocycle: Associated H^1 cocycle (if any)
    """
    conflict_type: ConflictType
    severity: float
    affected_nodes: List[str]
    affected_edges: List[Tuple[str, str]]
    description: str
    suggested_fix: Optional[str] = None
    cocycle: Optional[Cocycle] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            'type': self.conflict_type.value,
            'severity': self.severity,
            'affected_nodes': self.affected_nodes,
            'affected_edges': [(s, t) for s, t in self.affected_edges],
            'description': self.description,
            'suggested_fix': self.suggested_fix
        }


class ConflictAnalyzer:
    """
    Analyze sheaf cohomology to detect semantic conflicts.

    This is the "refactoring AI" component - it identifies
    conceptual debt and suggests improvements.
    """

    def __init__(self, sheaf: SemanticSheaf):
        """
        Initialize conflict analyzer.

        Args:
            sheaf: Semantic sheaf to analyze
        """
        self.sheaf = sheaf
        self.cohomology = SheafCohomology(sheaf)
        self.graph = sheaf.graph
        self.embeddings = sheaf.embeddings

    def detect_conflicts(self) -> List[SemanticConflict]:
        """
        Detect all semantic conflicts.

        Returns:
            List of detected conflicts
        """
        conflicts = []

        # Compute cohomology
        h1_cocycles = self.cohomology.compute_h1_simple()

        # Analyze each obstruction
        for cocycle in h1_cocycles:
            if cocycle.is_trivial():
                continue

            # Classify conflict type
            conflict_type = self._classify_conflict(cocycle)

            # Extract affected nodes and edges
            affected_edges = list(cocycle.data.keys())
            affected_nodes = list(set(
                node for edge in affected_edges for node in edge
            ))

            # Compute severity
            severity = self._compute_severity(cocycle)

            # Generate description
            description = self._generate_description(cocycle, conflict_type)

            # Generate suggested fix
            suggested_fix = self._suggest_fix(cocycle, conflict_type)

            conflict = SemanticConflict(
                conflict_type=conflict_type,
                severity=severity,
                affected_nodes=affected_nodes,
                affected_edges=affected_edges,
                description=description,
                suggested_fix=suggested_fix,
                cocycle=cocycle
            )

            conflicts.append(conflict)

        # Sort by severity
        conflicts.sort(key=lambda c: c.severity, reverse=True)

        return conflicts

    def _classify_conflict(self, cocycle: Cocycle) -> ConflictType:
        """
        Classify the type of conflict.

        Args:
            cocycle: 1-cocycle to classify

        Returns:
            Conflict type
        """
        # If it's associated with a cycle, likely circular dependency
        if cocycle.cycle:
            return ConflictType.CIRCULAR_DEPENDENCY

        # Check edges for specific conflict patterns
        for edge in cocycle.data.keys():
            source, target = edge

            if source not in self.embeddings or target not in self.embeddings:
                continue

            source_vec = self.embeddings[source]
            target_vec = self.embeddings[target]

            # Get metadata if available (from LLM embeddings)
            source_meta = source_vec.metadata or {}
            target_meta = target_vec.metadata or {}

            # Check for notation mismatch
            # Examples: AddGroup vs Group (additive vs multiplicative notation)
            notation_keywords = {'add', 'mul', 'plus', 'times', 'additive', 'multiplicative'}
            source_name_lower = source.lower()
            target_name_lower = target.lower()

            has_add_notation = any(kw in source_name_lower or kw in target_name_lower
                                  for kw in ['add', 'plus', 'additive'])
            has_mul_notation = any(kw in source_name_lower or kw in target_name_lower
                                  for kw in ['mul', 'times', 'multiplicative'])

            # If both notations present in related concepts, likely notation mismatch
            if has_add_notation and has_mul_notation:
                source_concepts = source_vec.concepts
                target_concepts = target_vec.concepts

                # Check if they share core concepts (e.g., both involve "group")
                shared_concepts = source_concepts & target_concepts
                if shared_concepts:
                    return ConflictType.NOTATION_MISMATCH

            # Check for type inconsistency
            # Example: NatMonoid presented as Group (missing inverses)
            # Look for "monoid" in name but expecting "group" properties
            if 'monoid' in source_name_lower or 'monoid' in target_name_lower:
                if 'group' in source_name_lower or 'group' in target_name_lower:
                    return ConflictType.TYPE_INCONSISTENCY

            # Check for axiom gap
            # Example: QuotientGroup requires normality but doesn't state it
            source_axioms = source_vec.axioms
            target_axioms = target_vec.axioms

            # If target has significantly fewer axioms than expected based on source
            if source_axioms and target_axioms:
                if len(target_axioms) < len(source_axioms) * 0.5:
                    # Target might be missing required axioms
                    return ConflictType.AXIOM_GAP

            # Check for axiom inconsistency
            if source_axioms and target_axioms:
                # If axioms are completely different, might be inconsistent
                if len(source_axioms & target_axioms) == 0:
                    return ConflictType.AXIOM_INCONSISTENCY

            # Check for concept mismatch
            source_concepts = source_vec.concepts
            target_concepts = target_vec.concepts

            # If concepts don't overlap much, it's a mismatch
            if source_concepts and target_concepts:
                overlap = len(source_concepts & target_concepts)
                total = len(source_concepts | target_concepts)

                if total > 0 and overlap / total < 0.3:
                    return ConflictType.CONCEPT_MISMATCH

            # Check abstraction level mismatch (if metadata available)
            source_abstraction = source_meta.get('abstraction_level')
            target_abstraction = target_meta.get('abstraction_level')

            if source_abstraction is not None and target_abstraction is not None:
                # If abstraction levels differ significantly
                if abs(source_abstraction - target_abstraction) > 0.5:
                    return ConflictType.ABSTRACTION_LEAK

        # Default to abstraction leak
        return ConflictType.ABSTRACTION_LEAK

    def _compute_severity(self, cocycle: Cocycle) -> float:
        """
        Compute severity of conflict.

        Args:
            cocycle: 1-cocycle

        Returns:
            Severity score (0-1)
        """
        # Base severity on magnitude
        base_severity = min(1.0, cocycle.norm / 2.0)

        # Increase severity for cycles
        if cocycle.cycle:
            base_severity = min(1.0, base_severity * 1.5)

        # Increase severity based on number of affected nodes
        num_affected = len(set(
            node for edge in cocycle.data.keys() for node in edge
        ))

        if num_affected > 5:
            base_severity = min(1.0, base_severity * 1.2)

        return base_severity

    def _generate_description(self, cocycle: Cocycle,
                            conflict_type: ConflictType) -> str:
        """
        Generate human-readable description of conflict.

        Args:
            cocycle: 1-cocycle
            conflict_type: Type of conflict

        Returns:
            Description string
        """
        if conflict_type == ConflictType.CIRCULAR_DEPENDENCY:
            if cocycle.cycle:
                cycle_str = ' -> '.join(cocycle.cycle[:4])
                if len(cocycle.cycle) > 4:
                    cycle_str += ' -> ...'

                return (f"Circular semantic dependency detected: {cycle_str}. "
                       f"This creates conceptual inconsistency as definitions "
                       f"implicitly depend on each other.")

        elif conflict_type == ConflictType.NOTATION_MISMATCH:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            return (f"Notation mismatch between '{source}' and '{target}': "
                   f"these definitions use different notational conventions "
                   f"(e.g., additive vs multiplicative) for the same underlying concept. "
                   f"This creates confusion and potential errors.")

        elif conflict_type == ConflictType.TYPE_INCONSISTENCY:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            return (f"Type inconsistency between '{source}' and '{target}': "
                   f"a structure is presented as satisfying stronger properties than it actually has "
                   f"(e.g., monoid presented as group, missing required operations like inverses). "
                   f"This is a serious logical error.")

        elif conflict_type == ConflictType.AXIOM_GAP:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            return (f"Axiom gap detected at '{source}' -> '{target}': "
                   f"the target definition requires certain properties (axioms) that are not "
                   f"explicitly stated or verified. This can lead to unsound reasoning.")

        elif conflict_type == ConflictType.CONCEPT_MISMATCH:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            if source in self.embeddings and target in self.embeddings:
                source_concepts = self.embeddings[source].concepts
                target_concepts = self.embeddings[target].concepts

                missing = source_concepts - target_concepts

                if missing:
                    concept_list = ', '.join(list(missing)[:3])
                    return (f"Concept mismatch between '{source}' and '{target}': "
                           f"source uses concepts ({concept_list}) not present in target. "
                           f"This suggests a semantic abstraction gap.")

        elif conflict_type == ConflictType.AXIOM_INCONSISTENCY:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            return (f"Axiom inconsistency between '{source}' and '{target}': "
                   f"they appear to rely on incompatible foundational assumptions. "
                   f"This may indicate a need for abstraction unification.")

        elif conflict_type == ConflictType.ABSTRACTION_LEAK:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            return (f"Abstraction leak detected at '{source}' -> '{target}': "
                   f"semantic information is not properly preserved across this "
                   f"dependency. Consider introducing an intermediate abstraction.")

        return "Semantic conflict detected."

    def _suggest_fix(self, cocycle: Cocycle,
                    conflict_type: ConflictType) -> Optional[str]:
        """
        Suggest a fix for the conflict.

        Args:
            cocycle: 1-cocycle
            conflict_type: Type of conflict

        Returns:
            Suggested fix string, or None
        """
        if conflict_type == ConflictType.CIRCULAR_DEPENDENCY:
            return ("Break the circular dependency by introducing a common "
                   "abstraction that both sides depend on. Consider extracting "
                   "shared concepts into a separate foundational module.")

        elif conflict_type == ConflictType.NOTATION_MISMATCH:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            return (f"Standardize notation between '{source}' and '{target}'. "
                   f"Either: (1) Use a consistent notation throughout (choose additive OR multiplicative), "
                   f"or (2) Create explicit conversion functions that map between notations, "
                   f"or (3) Use a polymorphic interface that abstracts over notation differences.")

        elif conflict_type == ConflictType.TYPE_INCONSISTENCY:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            return (f"Fix type inconsistency at '{source}' -> '{target}': "
                   f"Either: (1) Correct the definition to actually satisfy the claimed properties, "
                   f"or (2) Use a weaker type that accurately represents the available structure, "
                   f"or (3) Add the missing operations/proofs required by the stronger type.")

        elif conflict_type == ConflictType.AXIOM_GAP:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            return (f"Fill axiom gap at '{source}' -> '{target}': "
                   f"Explicitly state and verify all required axioms. "
                   f"Add type class constraints or proof obligations that enforce the missing properties. "
                   f"For example, if normality is required, add [Normal H G] constraint.")

        elif conflict_type == ConflictType.CONCEPT_MISMATCH:
            edge = list(cocycle.data.keys())[0]
            source, target = edge

            if source in self.embeddings and target in self.embeddings:
                missing = self.embeddings[source].concepts - self.embeddings[target].concepts

                if missing:
                    concepts = ', '.join(list(missing)[:2])
                    return (f"Enrich '{target}' to include concepts: {concepts}. "
                           f"Alternatively, create an intermediate abstraction that "
                           f"bridges these semantic domains.")

        elif conflict_type == ConflictType.AXIOM_INCONSISTENCY:
            return ("Unify the axiomatic foundations by identifying a common "
                   "generalization. Consider whether these should actually depend "
                   "on a shared abstract interface.")

        elif conflict_type == ConflictType.ABSTRACTION_LEAK:
            return ("Introduce an abstraction layer that explicitly handles the "
                   "semantic transformation. This could be a type class, interface, "
                   "or intermediate definition that bridges the conceptual gap.")

        return None

    def analyze_conceptual_debt(self) -> Dict:
        """
        Analyze overall conceptual debt in the codebase.

        Returns:
            Dictionary with debt metrics and analysis
        """
        conflicts = self.detect_conflicts()

        # Compute Betti numbers
        betti = self.cohomology.compute_betti_numbers()

        # Count conflicts by type
        conflict_counts = {}
        for conflict in conflicts:
            conflict_type = conflict.conflict_type.value
            conflict_counts[conflict_type] = conflict_counts.get(conflict_type, 0) + 1

        # Compute severity distribution
        severity_high = len([c for c in conflicts if c.severity >= 0.7])
        severity_medium = len([c for c in conflicts if 0.3 <= c.severity < 0.7])
        severity_low = len([c for c in conflicts if c.severity < 0.3])

        # Overall debt score (0-1)
        if not conflicts:
            debt_score = 0.0
        else:
            debt_score = min(1.0, (
                betti['beta_1'] * 0.3 +
                severity_high * 0.5 +
                severity_medium * 0.2
            ) / 10.0)

        return {
            'debt_score': debt_score,
            'total_conflicts': len(conflicts),
            'betti_1': betti['beta_1'],
            'severity_distribution': {
                'high': severity_high,
                'medium': severity_medium,
                'low': severity_low
            },
            'conflict_types': conflict_counts,
            'conflicts': [c.to_dict() for c in conflicts[:10]]  # Top 10
        }

    def generate_refactoring_plan(self) -> str:
        """
        Generate a refactoring plan to address conflicts.

        Returns:
            Human-readable refactoring plan
        """
        conflicts = self.detect_conflicts()
        debt_analysis = self.analyze_conceptual_debt()

        plan = []
        plan.append("REFACTORING PLAN")
        plan.append("=" * 60)
        plan.append("")

        plan.append(f"Conceptual Debt Score: {debt_analysis['debt_score']:.2f}")
        plan.append(f"Total Conflicts: {debt_analysis['total_conflicts']}")
        plan.append("")

        if debt_analysis['debt_score'] < 0.2:
            plan.append("Status: HEALTHY")
            plan.append("The codebase has low conceptual debt.")
        elif debt_analysis['debt_score'] < 0.5:
            plan.append("Status: MODERATE DEBT")
            plan.append("Some refactoring would improve semantic clarity.")
        else:
            plan.append("Status: HIGH DEBT")
            plan.append("Significant refactoring recommended to improve maintainability.")

        plan.append("")

        if conflicts:
            plan.append("Recommended Actions (by priority):")
            plan.append("")

            for i, conflict in enumerate(conflicts[:5], 1):
                plan.append(f"{i}. {conflict.conflict_type.value.upper()} "
                          f"(severity: {conflict.severity:.2f})")
                plan.append(f"   Affected: {', '.join(conflict.affected_nodes[:3])}")

                if len(conflict.affected_nodes) > 3:
                    plan.append(f"            (and {len(conflict.affected_nodes) - 3} more)")

                plan.append(f"   Issue: {conflict.description[:100]}...")

                if conflict.suggested_fix:
                    plan.append(f"   Fix: {conflict.suggested_fix[:100]}...")

                plan.append("")

        plan.append("=" * 60)

        return '\n'.join(plan)


if __name__ == "__main__":
    print("ConflictAnalyzer module loaded")

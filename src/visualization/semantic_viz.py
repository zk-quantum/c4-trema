"""
Semantic conflict visualization for C^4 analysis.

Creates visual representations of:
- Dependency graphs with conflict highlighting
- Semantic consistency heat maps
- Conflict type distributions
- Abstraction level analysis
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
import numpy as np
from typing import Dict, List, Optional, Tuple
from pathlib import Path

from sheaf.semantic_sheaf import SemanticSheaf
from sheaf.cohomology import SheafCohomology
from sheaf.conflicts import ConflictAnalyzer, SemanticConflict


class SemanticVisualizer:
    """
    Visualize C^4 semantic analysis results.
    """

    def __init__(self, sheaf: SemanticSheaf,
                 analyzer: Optional[ConflictAnalyzer] = None):
        """
        Initialize visualizer.

        Args:
            sheaf: Semantic sheaf to visualize
            analyzer: Optional conflict analyzer (creates one if not provided)
        """
        self.sheaf = sheaf
        self.graph = sheaf.graph
        self.embeddings = sheaf.embeddings
        self.analyzer = analyzer or ConflictAnalyzer(sheaf)

        # Compute analysis
        self.cohomology = SheafCohomology(sheaf)
        self.consistency = sheaf.analyze_consistency()
        self.conflicts = self.analyzer.detect_conflicts()
        self.betti = self.cohomology.compute_betti_numbers()
        self.debt = self.analyzer.analyze_conceptual_debt()

    def plot_dependency_graph(self, output_path: Optional[str] = None,
                             figsize: Tuple[int, int] = (16, 12),
                             layout: str = 'spring') -> plt.Figure:
        """
        Plot dependency graph with semantic conflict highlighting.

        Args:
            output_path: Path to save figure (optional)
            figsize: Figure size (width, height)
            layout: Layout algorithm ('spring', 'circular', 'kamada_kawai')

        Returns:
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Choose layout
        if layout == 'spring':
            pos = nx.spring_layout(self.graph, k=2, iterations=50, seed=42)
        elif layout == 'circular':
            pos = nx.circular_layout(self.graph)
        elif layout == 'kamada_kawai':
            pos = nx.kamada_kawai_layout(self.graph)
        else:
            pos = nx.spring_layout(self.graph, seed=42)

        # Node sizes based on degree (importance)
        node_sizes = []
        for node in self.graph.nodes():
            degree = self.graph.degree(node)
            size = 300 + degree * 200
            node_sizes.append(size)

        # Node colors based on abstraction level (if available from LLM)
        node_colors = []
        for node in self.graph.nodes():
            if node in self.embeddings:
                meta = self.embeddings[node].metadata or {}
                abstraction = meta.get('abstraction_level', 0.5)
                # Blue (concrete 0.0) [WARNING] Yellow (0.5) [WARNING] Red (abstract 1.0)
                color = plt.cm.RdYlBu_r(abstraction)
            else:
                color = 'lightgray'
            node_colors.append(color)

        # Edge colors and widths based on semantic consistency
        edge_colors = []
        edge_widths = []
        consistency_scores = {(s, t): score['similarity']
                            for score in self.consistency.get('consistency_scores', [])
                            for s, t in [score['edge']]}

        for edge in self.graph.edges():
            similarity = consistency_scores.get(edge, 1.0)

            # Color: Green (1.0 consistent) [WARNING] Yellow (0.5) [WARNING] Red (0.0 inconsistent)
            color = plt.cm.RdYlGn(similarity)
            edge_colors.append(color)

            # Width: thicker for more inconsistent edges
            width = 1.0 + (1.0 - similarity) * 4.0
            edge_widths.append(width)

        # Draw graph
        nx.draw_networkx_nodes(self.graph, pos,
                              node_size=node_sizes,
                              node_color=node_colors,
                              alpha=0.9,
                              edgecolors='black',
                              linewidths=1,
                              ax=ax)

        nx.draw_networkx_edges(self.graph, pos,
                              edge_color=edge_colors,
                              width=edge_widths,
                              alpha=0.7,
                              arrows=True,
                              arrowsize=20,
                              arrowstyle='->',
                              connectionstyle='arc3,rad=0.1',
                              ax=ax)

        nx.draw_networkx_labels(self.graph, pos,
                               font_size=8,
                               font_weight='bold',
                               ax=ax)

        # Title with key statistics
        title = (f"C^4 Semantic Dependency Analysis\n"
                f"Nodes: {self.graph.number_of_nodes()}, "
                f"Edges: {self.graph.number_of_edges()}, "
                f"[WARNING][WARNING]: {self.betti['beta_1']}, "
                f"Conflicts: {len(self.conflicts)}, "
                f"Debt: {self.debt['debt_score']:.2f}")

        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)

        # Legend
        legend_elements = [
            mpatches.Patch(color=plt.cm.RdYlBu_r(0.0), label='Concrete (abstraction=0)'),
            mpatches.Patch(color=plt.cm.RdYlBu_r(0.5), label='Mixed (abstraction=0.5)'),
            mpatches.Patch(color=plt.cm.RdYlBu_r(1.0), label='Abstract (abstraction=1)'),
            mpatches.Patch(color='white', label=''),
            mpatches.Patch(color=plt.cm.RdYlGn(1.0), label='Consistent edges (sim>0.7)'),
            mpatches.Patch(color=plt.cm.RdYlGn(0.5), label='Moderate (simH0.5)'),
            mpatches.Patch(color=plt.cm.RdYlGn(0.0), label='Inconsistent (sim<0.3)'),
        ]
        ax.legend(handles=legend_elements, loc='upper left', fontsize=9,
                 framealpha=0.9)

        ax.axis('off')
        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved dependency graph to: {output_path}")

        return fig

    def plot_conflict_heatmap(self, output_path: Optional[str] = None,
                             figsize: Tuple[int, int] = (14, 12)) -> plt.Figure:
        """
        Plot heat map showing conflict severity between all node pairs.

        Args:
            output_path: Path to save figure
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        # Create adjacency matrix with conflict severity
        nodes = sorted(self.graph.nodes())
        n = len(nodes)
        node_idx = {node: i for i, node in enumerate(nodes)}

        conflict_matrix = np.zeros((n, n))

        # Fill matrix with conflict severities
        for conflict in self.conflicts:
            for edge in conflict.affected_edges:
                s, t = edge
                if s in node_idx and t in node_idx:
                    i, j = node_idx[s], node_idx[t]
                    # Use maximum severity if multiple conflicts on same edge
                    conflict_matrix[i, j] = max(conflict_matrix[i, j],
                                               conflict.severity)

        # Create heat map
        fig, ax = plt.subplots(figsize=figsize)

        im = ax.imshow(conflict_matrix, cmap='YlOrRd', aspect='auto',
                      vmin=0, vmax=1, interpolation='nearest')

        # Set ticks and labels
        ax.set_xticks(np.arange(n))
        ax.set_yticks(np.arange(n))
        ax.set_xticklabels(nodes, rotation=45, ha='right', fontsize=7)
        ax.set_yticklabels(nodes, fontsize=7)

        # Colorbar
        cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label('Conflict Severity', rotation=270, labelpad=20, fontsize=12)

        # Title
        ax.set_title('Semantic Conflict Heat Map\n'
                    '(Darker colors = More severe conflicts)',
                    fontsize=14, fontweight='bold', pad=20)

        # Grid for readability
        ax.set_xticks(np.arange(n) - 0.5, minor=True)
        ax.set_yticks(np.arange(n) - 0.5, minor=True)
        ax.grid(which='minor', color='gray', linestyle='-', linewidth=0.5, alpha=0.3)

        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved conflict heat map to: {output_path}")

        return fig

    def plot_conflict_distribution(self, output_path: Optional[str] = None,
                                   figsize: Tuple[int, int] = (14, 6)) -> plt.Figure:
        """
        Plot distribution of conflict types and severities.

        Args:
            output_path: Path to save figure
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)

        # Conflict types distribution
        type_counts = {}
        for conflict in self.conflicts:
            conflict_type = conflict.conflict_type.value
            type_counts[conflict_type] = type_counts.get(conflict_type, 0) + 1

        if type_counts:
            types = list(type_counts.keys())
            counts = list(type_counts.values())

            # Use distinct colors for each conflict type
            colors = plt.cm.Set3(np.linspace(0, 1, len(types)))
            bars = ax1.bar(range(len(types)), counts, color=colors,
                          edgecolor='black', linewidth=1.5)

            ax1.set_xticks(range(len(types)))
            ax1.set_xticklabels([t.replace('_', '\n') for t in types],
                               rotation=0, ha='center', fontsize=9)
            ax1.set_ylabel('Count', fontsize=11)
            ax1.set_title('Conflict Types Distribution', fontsize=12, fontweight='bold')
            ax1.grid(axis='y', alpha=0.3, linestyle='--')

            # Add counts on top of bars
            for bar, count in zip(bars, counts):
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height,
                        f'{count}',
                        ha='center', va='bottom', fontsize=10, fontweight='bold')

        # Severity distribution
        severities = [c.severity for c in self.conflicts]

        if severities:
            n, bins, patches = ax2.hist(severities, bins=20, color='coral',
                                       alpha=0.8, edgecolor='black', linewidth=1.2)

            # Color bars by severity
            for i, patch in enumerate(patches):
                severity_val = (bins[i] + bins[i+1]) / 2
                patch.set_facecolor(plt.cm.YlOrRd(severity_val))

            mean_sev = np.mean(severities)
            ax2.axvline(mean_sev, color='red', linestyle='--',
                       linewidth=2.5, label=f'Mean: {mean_sev:.2f}')

            ax2.set_xlabel('Severity', fontsize=11)
            ax2.set_ylabel('Count', fontsize=11)
            ax2.set_title('Conflict Severity Distribution', fontsize=12, fontweight='bold')
            ax2.legend(fontsize=10)
            ax2.grid(axis='y', alpha=0.3, linestyle='--')

        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved conflict distribution to: {output_path}")

        return fig

    def plot_semantic_consistency(self, output_path: Optional[str] = None,
                                  figsize: Tuple[int, int] = (14, 8)) -> plt.Figure:
        """
        Plot semantic consistency across all edges.

        Args:
            output_path: Path to save figure
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        consistency_scores = self.consistency.get('consistency_scores', [])

        if not consistency_scores:
            print("[WARNING] No consistency scores available")
            return None

        # Sort by similarity (least consistent first)
        sorted_scores = sorted(consistency_scores,
                             key=lambda x: x['similarity'])

        edges = [f"{s['edge'][0][:20]}\n[WARNING]\n{s['edge'][1][:20]}"
                for s in sorted_scores]
        similarities = [s['similarity'] for s in sorted_scores]

        fig, ax = plt.subplots(figsize=figsize)

        # Color based on consistency
        colors = [plt.cm.RdYlGn(sim) for sim in similarities]

        bars = ax.barh(range(len(edges)), similarities, color=colors,
                      edgecolor='black', linewidth=0.8)

        # Threshold lines for interpretation
        ax.axvline(0.7, color='darkgreen', linestyle='--', alpha=0.6,
                  linewidth=2, label='Good (similarity > 0.7)')
        ax.axvline(0.4, color='darkorange', linestyle='--', alpha=0.6,
                  linewidth=2, label='Warning (similarity < 0.4)')

        ax.set_yticks(range(len(edges)))
        ax.set_yticklabels(edges, fontsize=6)
        ax.set_xlabel('Semantic Similarity', fontsize=12)
        ax.set_title('Edge Semantic Consistency\n'
                    '(Red = Highly Inconsistent, Yellow = Moderate, Green = Consistent)',
                    fontsize=13, fontweight='bold', pad=15)
        ax.legend(fontsize=10, loc='lower right')
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        ax.set_xlim(0, 1)

        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved semantic consistency plot to: {output_path}")

        return fig

    def plot_abstraction_levels(self, output_path: Optional[str] = None,
                                figsize: Tuple[int, int] = (14, 6)) -> plt.Figure:
        """
        Plot abstraction level distribution (if LLM embeddings used).

        Args:
            output_path: Path to save figure
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        # Extract abstraction levels from metadata
        abstractions = []
        node_names = []

        for node, vec in self.embeddings.items():
            meta = vec.metadata or {}
            abstraction = meta.get('abstraction_level')
            if abstraction is not None:
                abstractions.append(abstraction)
                node_names.append(node)

        if not abstractions:
            print("[WARNING] No abstraction level data available (requires LLM embeddings)")
            return None

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)

        # Histogram of abstraction levels
        n, bins, patches = ax1.hist(abstractions, bins=20, edgecolor='black',
                                    linewidth=1.2, alpha=0.8)

        # Color histogram bars by abstraction level
        for i, patch in enumerate(patches):
            abstraction_val = (bins[i] + bins[i+1]) / 2
            patch.set_facecolor(plt.cm.RdYlBu_r(abstraction_val))

        ax1.set_xlabel('Abstraction Level', fontsize=11)
        ax1.set_ylabel('Count', fontsize=11)
        ax1.set_title('Abstraction Level Distribution', fontsize=12, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        ax1.axvline(0.5, color='black', linestyle='--', alpha=0.5,
                   label='Midpoint (0.5)')
        ax1.legend()

        # Bar chart of individual nodes sorted by abstraction
        sorted_data = sorted(zip(node_names, abstractions), key=lambda x: x[1])
        names, levels = zip(*sorted_data)

        colors = [plt.cm.RdYlBu_r(level) for level in levels]
        bars = ax2.barh(range(len(names)), levels, color=colors,
                       edgecolor='black', linewidth=0.5)

        ax2.set_yticks(range(len(names)))
        ax2.set_yticklabels([n[:25] for n in names], fontsize=7)
        ax2.set_xlabel('Abstraction Level', fontsize=11)
        ax2.set_title('Node Abstraction Levels\n(Blue=Concrete, Red=Abstract)',
                     fontsize=12, fontweight='bold')
        ax2.grid(axis='x', alpha=0.3, linestyle='--')
        ax2.set_xlim(0, 1)

        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved abstraction levels plot to: {output_path}")

        return fig

    def generate_report(self, output_dir: str) -> None:
        """
        Generate complete visual analysis report.

        Args:
            output_dir: Directory to save all visualizations
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n{'='*70}")
        print(f"GENERATING C^4 VISUAL REPORT")
        print(f"{'='*70}")
        print(f"Output directory: {output_dir}")
        print()

        # 1. Dependency graph with conflicts
        print("1. Generating dependency graph with conflict highlighting...")
        self.plot_dependency_graph(
            output_path=str(output_dir / 'dependency_graph.png')
        )
        plt.close()

        # 2. Conflict heat map
        print("2. Generating conflict severity heat map...")
        self.plot_conflict_heatmap(
            output_path=str(output_dir / 'conflict_heatmap.png')
        )
        plt.close()

        # 3. Conflict distribution
        print("3. Generating conflict type and severity distribution...")
        self.plot_conflict_distribution(
            output_path=str(output_dir / 'conflict_distribution.png')
        )
        plt.close()

        # 4. Semantic consistency
        print("4. Generating semantic consistency analysis...")
        self.plot_semantic_consistency(
            output_path=str(output_dir / 'semantic_consistency.png')
        )
        plt.close()

        # 5. Abstraction levels (if available)
        print("5. Generating abstraction level analysis...")
        fig = self.plot_abstraction_levels(
            output_path=str(output_dir / 'abstraction_levels.png')
        )
        if fig:
            plt.close()

        print()
        print(f"{'='*70}")
        print(" VISUAL REPORT COMPLETE")
        print(f"{'='*70}")
        print("\nGenerated visualizations:")
        print(f"  1. dependency_graph.png - Full semantic dependency graph")
        print(f"  2. conflict_heatmap.png - Conflict severity matrix")
        print(f"  3. conflict_distribution.png - Conflict types and severities")
        print(f"  4. semantic_consistency.png - Edge-by-edge consistency")
        print(f"  5. abstraction_levels.png - Node abstraction analysis (if LLM used)")
        print()
        print(f"View the report in: {output_dir}")
        print()


if __name__ == "__main__":
    print("SemanticVisualizer module loaded")

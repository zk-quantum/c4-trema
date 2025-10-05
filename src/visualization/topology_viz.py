"""
Topological visualization for TReMA persistent homology analysis.

Creates visual representations of:
- Persistence diagrams
- Barcode plots
- Filtration visualization
- Homology feature analysis
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
import numpy as np
from typing import Dict, List, Optional, Tuple
from pathlib import Path

from topology.homology import GUDHI_AVAILABLE
if GUDHI_AVAILABLE:
    from topology.homology import PersistentHomology

from topology.filtration import GraphFiltration
from topology.features import TopologicalFeatures


class TopologyVisualizer:
    """
    Visualize TReMA persistent homology results.
    """

    def __init__(self, graph: nx.DiGraph,
                 filtration: Optional[GraphFiltration] = None):
        """
        Initialize visualizer.

        Args:
            graph: Dependency graph
            filtration: Optional graph filtration (creates degree filtration if not provided)
        """
        self.graph = graph
        self.filtration = filtration or GraphFiltration(graph)
        self.degree_filt = self.filtration.degree_filtration()

        # Compute homology if Gudhi available
        self.homology_available = GUDHI_AVAILABLE
        if GUDHI_AVAILABLE:
            self.ph = PersistentHomology()
            self.diagram = self.ph.compute_persistence(
                graph,
                self.degree_filt.values,
                max_dimension=2
            )
            self.features = TopologicalFeatures()

    def plot_persistence_diagram(self, output_path: Optional[str] = None,
                                figsize: Tuple[int, int] = (12, 10)) -> plt.Figure:
        """
        Plot persistence diagram showing topological features.

        Args:
            output_path: Path to save figure
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        if not self.homology_available:
            print(" Gudhi not available - cannot plot persistence diagram")
            print("Install with: pip install gudhi")
            return None

        fig, ax = plt.subplots(figsize=figsize)

        # Extract persistence pairs by dimension
        h0_pairs = []
        h1_pairs = []
        h2_pairs = []

        for dim, (birth, death) in self.diagram:
            if death ==  float('inf'):
                death = self.degree_filt.max_value * 1.1  # Plot infinite bars slightly beyond

            if dim == 0:
                h0_pairs.append((birth, death))
            elif dim == 1:
                h1_pairs.append((birth, death))
            elif dim == 2:
                h2_pairs.append((birth, death))

        # Plot each dimension with different colors
        if h0_pairs:
            births, deaths = zip(*h0_pairs)
            ax.scatter(births, deaths, c='blue', s=100, alpha=0.6,
                      label=f'Hp (components, n={len(h0_pairs)})', marker='o')

        if h1_pairs:
            births, deaths = zip(*h1_pairs)
            ax.scatter(births, deaths, c='red', s=100, alpha=0.6,
                      label=f'H (loops, n={len(h1_pairs)})', marker='s')

        if h2_pairs:
            births, deaths = zip(*h2_pairs)
            ax.scatter(births, deaths, c='green', s=100, alpha=0.6,
                      label=f'H (voids, n={len(h2_pairs)})', marker='^')

        # Diagonal line (birth = death)
        max_val = self.degree_filt.max_value * 1.1
        ax.plot([0, max_val], [0, max_val], 'k--', alpha=0.3, linewidth=2,
               label='Birth = Death')

        ax.set_xlabel('Birth', fontsize=12)
        ax.set_ylabel('Death', fontsize=12)
        ax.set_title('Persistence Diagram\n(Distance from diagonal = feature persistence)',
                    fontsize=14, fontweight='bold', pad=15)
        ax.legend(fontsize=10, loc='upper left')
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_aspect('equal', adjustable='box')

        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved persistence diagram to: {output_path}")

        return fig

    def plot_barcode(self, output_path: Optional[str] = None,
                    figsize: Tuple[int, int] = (12, 8)) -> plt.Figure:
        """
        Plot barcode diagram showing feature lifespans.

        Args:
            output_path: Path to save figure
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        if not self.homology_available:
            print(" Gudhi not available - cannot plot barcode")
            print("Install with: pip install gudhi")
            return None

        fig, ax = plt.subplots(figsize=figsize)

        # Separate by dimension
        h0_bars = []
        h1_bars = []
        h2_bars = []

        for dim, (birth, death) in self.diagram:
            if death == float('inf'):
                death = self.degree_filt.max_value * 1.1

            if dim == 0:
                h0_bars.append((birth, death))
            elif dim == 1:
                h1_bars.append((birth, death))
            elif dim == 2:
                h2_bars.append((birth, death))

        # Sort by birth time
        h0_bars.sort(key=lambda x: x[0])
        h1_bars.sort(key=lambda x: x[0])
        h2_bars.sort(key=lambda x: x[0])

        y_pos = 0

        # Plot H
        for birth, death in h2_bars:
            ax.barh(y_pos, death - birth, left=birth, height=0.8,
                   color='green', alpha=0.7, edgecolor='black', linewidth=0.5)
            y_pos += 1

        h2_end = y_pos
        if h2_bars:
            y_pos += 0.5  # Spacing

        # Plot H
        for birth, death in h1_bars:
            ax.barh(y_pos, death - birth, left=birth, height=0.8,
                   color='red', alpha=0.7, edgecolor='black', linewidth=0.5)
            y_pos += 1

        h1_end = y_pos
        if h1_bars:
            y_pos += 0.5

        # Plot Hp
        for birth, death in h0_bars:
            ax.barh(y_pos, death - birth, left=birth, height=0.8,
                   color='blue', alpha=0.7, edgecolor='black', linewidth=0.5)
            y_pos += 1

        # Add dimension labels
        if h0_bars:
            ax.text(-0.5, y_pos - len(h0_bars) / 2, 'Hp',
                   fontsize=12, fontweight='bold', ha='right', va='center')

        if h1_bars:
            ax.text(-0.5, h1_end - len(h1_bars) / 2, 'H',
                   fontsize=12, fontweight='bold', ha='right', va='center')

        if h2_bars:
            ax.text(-0.5, h2_end - len(h2_bars) / 2, 'H',
                   fontsize=12, fontweight='bold', ha='right', va='center')

        ax.set_xlabel('Filtration Value', fontsize=12)
        ax.set_ylabel('Features', fontsize=12)
        ax.set_title('Persistence Barcode\n(Longer bars = More persistent features)',
                    fontsize=14, fontweight='bold', pad=15)
        ax.set_ylim(-1, y_pos)
        ax.set_xlim(0, self.degree_filt.max_value * 1.1)
        ax.grid(True, alpha=0.3, linestyle='--', axis='x')

        # Legend
        legend_elements = [
            mpatches.Patch(color='blue', label='Hp (Connected components)'),
            mpatches.Patch(color='red', label='H (Loops/cycles)'),
            mpatches.Patch(color='green', label='H (Voids)'),
        ]
        ax.legend(handles=legend_elements, loc='upper right', fontsize=10)

        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved barcode plot to: {output_path}")

        return fig

    def plot_filtration_graph(self, threshold: float,
                             output_path: Optional[str] = None,
                             figsize: Tuple[int, int] = (14, 10)) -> plt.Figure:
        """
        Plot graph at specific filtration threshold.

        Args:
            threshold: Filtration threshold value
            output_path: Path to save figure
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=figsize)

        # Create subgraph of nodes below threshold
        nodes_below = [node for node, val in self.degree_filt.values.items()
                      if val <= threshold]
        subgraph = self.graph.subgraph(nodes_below).copy()

        if subgraph.number_of_nodes() == 0:
            print(f" No nodes below threshold {threshold}")
            return None

        # Layout
        pos = nx.spring_layout(subgraph, k=2, iterations=50, seed=42)

        # Node sizes based on filtration value
        node_sizes = []
        for node in subgraph.nodes():
            filt_val = self.degree_filt.values[node]
            size = 200 + (filt_val / self.degree_filt.max_value) * 800
            node_sizes.append(size)

        # Node colors based on filtration value
        node_colors = [self.degree_filt.values[node] for node in subgraph.nodes()]

        # Draw graph
        nodes = nx.draw_networkx_nodes(subgraph, pos,
                                      node_size=node_sizes,
                                      node_color=node_colors,
                                      cmap='viridis',
                                      alpha=0.9,
                                      edgecolors='black',
                                      linewidths=1,
                                      ax=ax)

        nx.draw_networkx_edges(subgraph, pos,
                              alpha=0.4,
                              arrows=True,
                              arrowsize=15,
                              ax=ax)

        nx.draw_networkx_labels(subgraph, pos,
                               font_size=7,
                               font_weight='bold',
                               ax=ax)

        # Colorbar
        cbar = plt.colorbar(nodes, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label('Filtration Value', rotation=270, labelpad=20, fontsize=11)

        ax.set_title(f'Graph at Filtration Threshold = {threshold:.2f}\n'
                    f'({subgraph.number_of_nodes()} nodes, '
                    f'{subgraph.number_of_edges()} edges visible)',
                    fontsize=14, fontweight='bold', pad=15)
        ax.axis('off')

        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved filtration graph to: {output_path}")

        return fig

    def plot_betti_numbers(self, output_path: Optional[str] = None,
                          figsize: Tuple[int, int] = (12, 6)) -> plt.Figure:
        """
        Plot Betti numbers from persistence diagram.

        Args:
            output_path: Path to save figure
            figsize: Figure size

        Returns:
            Matplotlib figure
        """
        if not self.homology_available:
            print(" Gudhi not available - cannot plot Betti numbers")
            print("Install with: pip install gudhi")
            return None

        analysis = self.features.analyze_persistence_diagram(self.diagram)

        fig, ax = plt.subplots(figsize=figsize)

        dimensions = [0, 1, 2]
        betti_numbers = [
            analysis['num_h0_features'],
            analysis['num_h1_features'],
            analysis['num_h2_features']
        ]

        colors = ['blue', 'red', 'green']
        bars = ax.bar(dimensions, betti_numbers, color=colors, alpha=0.7,
                     edgecolor='black', linewidth=1.5)

        # Add value labels on bars
        for bar, value in zip(bars, betti_numbers):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(value)}',
                   ha='center', va='bottom', fontsize=12, fontweight='bold')

        ax.set_xticks(dimensions)
        ax.set_xticklabels(['p\n(Components)', '\n(Loops)', '\n(Voids)'],
                          fontsize=11)
        ax.set_ylabel('Count', fontsize=12)
        ax.set_title('Betti Numbers (Topological Features)',
                    fontsize=14, fontweight='bold', pad=15)
        ax.grid(axis='y', alpha=0.3, linestyle='--')

        plt.tight_layout()

        if output_path:
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            print(f" Saved Betti numbers plot to: {output_path}")

        return fig

    def generate_report(self, output_dir: str) -> None:
        """
        Generate complete topological analysis report.

        Args:
            output_dir: Directory to save all visualizations
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n{'='*70}")
        print(f"GENERATING TREMA TOPOLOGY REPORT")
        print(f"{'='*70}")
        print(f"Output directory: {output_dir}")
        print()

        if not self.homology_available:
            print(" Gudhi not available - limited visualization")
            print("Install with: pip install gudhi")
            print()

            # Only plot filtration graph
            print("1. Generating filtration graph...")
            mid_threshold = self.degree_filt.max_value / 2
            self.plot_filtration_graph(
                threshold=mid_threshold,
                output_path=str(output_dir / 'filtration_graph.png')
            )
            plt.close()

            print()
            print(f"{'='*70}")
            print(" LIMITED TOPOLOGY REPORT COMPLETE")
            print(f"{'='*70}")
            print("\nGenerated visualization:")
            print(f"  1. filtration_graph.png - Dependency graph at mid-threshold")
            print()
            print(f"For full report, install Gudhi: pip install gudhi")
            return

        # 1. Persistence diagram
        print("1. Generating persistence diagram...")
        self.plot_persistence_diagram(
            output_path=str(output_dir / 'persistence_diagram.png')
        )
        plt.close()

        # 2. Barcode
        print("2. Generating persistence barcode...")
        self.plot_barcode(
            output_path=str(output_dir / 'barcode.png')
        )
        plt.close()

        # 3. Betti numbers
        print("3. Generating Betti numbers...")
        self.plot_betti_numbers(
            output_path=str(output_dir / 'betti_numbers.png')
        )
        plt.close()

        # 4. Filtration graphs at different thresholds
        print("4. Generating filtration graphs...")
        thresholds = [
            self.degree_filt.max_value * 0.25,
            self.degree_filt.max_value * 0.5,
            self.degree_filt.max_value * 0.75
        ]

        for i, threshold in enumerate(thresholds, 1):
            self.plot_filtration_graph(
                threshold=threshold,
                output_path=str(output_dir / f'filtration_t{i}.png')
            )
            plt.close()

        print()
        print(f"{'='*70}")
        print(" TOPOLOGY REPORT COMPLETE")
        print(f"{'='*70}")
        print("\nGenerated visualizations:")
        print(f"  1. persistence_diagram.png - Topological features by persistence")
        print(f"  2. barcode.png - Feature lifespans across filtration")
        print(f"  3. betti_numbers.png - Summary of topological dimensions")
        print(f"  4. filtration_t1.png - Graph at 25% threshold")
        print(f"  5. filtration_t2.png - Graph at 50% threshold")
        print(f"  6. filtration_t3.png - Graph at 75% threshold")
        print()
        print(f"View the report in: {output_dir}")
        print()


if __name__ == "__main__":
    print("TopologyVisualizer module loaded")

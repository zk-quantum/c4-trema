"""
Graph visualization utilities.
"""

import networkx as nx
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from typing import Optional, Dict, List
import numpy as np


class GraphVisualizer:
    """Visualize dependency graphs."""

    def __init__(self, graph: nx.DiGraph):
        """
        Initialize visualizer.

        Args:
            graph: NetworkX directed graph
        """
        self.graph = graph

    def plot_degree_distribution(self, save_path: Optional[str] = None):
        """
        Plot degree distribution.

        Args:
            save_path: Path to save figure (optional)
        """
        in_degrees = [d for n, d in self.graph.in_degree()]
        out_degrees = [d for n, d in self.graph.out_degree()]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # In-degree distribution
        ax1.hist(in_degrees, bins=50, edgecolor='black', alpha=0.7)
        ax1.set_xlabel('In-Degree (Number of Dependents)')
        ax1.set_ylabel('Frequency')
        ax1.set_title('In-Degree Distribution')
        ax1.set_yscale('log')

        # Out-degree distribution
        ax2.hist(out_degrees, bins=50, edgecolor='black', alpha=0.7, color='orange')
        ax2.set_xlabel('Out-Degree (Number of Dependencies)')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Out-Degree Distribution')
        ax2.set_yscale('log')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Saved degree distribution to {save_path}")
        else:
            plt.show()

    def plot_subgraph(self, nodes: List[str], layout: str = 'spring',
                      save_path: Optional[str] = None):
        """
        Plot a subgraph.

        Args:
            nodes: List of node names to include
            layout: Layout algorithm ('spring', 'circular', 'hierarchical')
            save_path: Path to save figure (optional)
        """
        # Create subgraph
        subgraph = self.graph.subgraph(nodes).copy()

        # Choose layout
        if layout == 'spring':
            pos = nx.spring_layout(subgraph, k=1, iterations=50)
        elif layout == 'circular':
            pos = nx.circular_layout(subgraph)
        elif layout == 'hierarchical':
            pos = nx.nx_agraph.graphviz_layout(subgraph, prog='dot')
        else:
            pos = nx.spring_layout(subgraph)

        plt.figure(figsize=(12, 8))

        # Draw nodes
        node_colors = []
        for node in subgraph.nodes():
            kind = subgraph.nodes[node].get('kind', 'unknown')
            color_map = {
                'theorem': 'lightblue',
                'lemma': 'lightgreen',
                'def': 'lightyellow',
                'axiom': 'lightcoral',
                'instance': 'lightpink'
            }
            node_colors.append(color_map.get(kind, 'lightgray'))

        nx.draw_networkx_nodes(subgraph, pos, node_color=node_colors,
                               node_size=500, alpha=0.8)

        # Draw edges
        nx.draw_networkx_edges(subgraph, pos, alpha=0.5,
                               arrows=True, arrowsize=15)

        # Draw labels
        nx.draw_networkx_labels(subgraph, pos, font_size=8)

        plt.title(f"Dependency Subgraph ({len(nodes)} nodes)")
        plt.axis('off')
        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Saved subgraph to {save_path}")
        else:
            plt.show()

    def plot_interactive_subgraph(self, nodes: List[str], save_path: Optional[str] = None):
        """
        Create interactive plot using Plotly.

        Args:
            nodes: List of node names to include
            save_path: Path to save HTML (optional)
        """
        subgraph = self.graph.subgraph(nodes).copy()

        # Create layout
        pos = nx.spring_layout(subgraph, k=1, iterations=50)

        # Create edge trace
        edge_x = []
        edge_y = []
        for edge in subgraph.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines'
        )

        # Create node trace
        node_x = []
        node_y = []
        node_text = []
        node_colors = []

        for node in subgraph.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)

            # Create hover text
            kind = subgraph.nodes[node].get('kind', 'unknown')
            in_deg = subgraph.in_degree(node)
            out_deg = subgraph.out_degree(node)
            text = f"{node}<br>Kind: {kind}<br>In: {in_deg}, Out: {out_deg}"
            node_text.append(text)

            # Color by kind
            color_map = {
                'theorem': 'lightblue',
                'lemma': 'lightgreen',
                'def': 'lightyellow',
                'axiom': 'lightcoral',
                'instance': 'lightpink'
            }
            node_colors.append(color_map.get(kind, 'lightgray'))

        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=[n.split('.')[-1] for n in subgraph.nodes()],  # Short names
            hovertext=node_text,
            textposition="top center",
            marker=dict(
                showscale=False,
                color=node_colors,
                size=15,
                line_width=2
            )
        )

        # Create figure
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           title=f'Dependency Graph ({len(nodes)} nodes)',
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=0, l=0, r=0, t=40),
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                       )

        if save_path:
            fig.write_html(save_path)
            print(f"Saved interactive graph to {save_path}")
        else:
            fig.show()


if __name__ == "__main__":
    print("GraphVisualizer module loaded")

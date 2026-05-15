# utils/graph_generator.py

import networkx as nx

from simulator.network import Network


class GraphGenerator:
    """
    Generates graph topologies and converts them
    into simulator Network objects.
    """

    # =========================================================
    # Conversion Helper
    # =========================================================

    @staticmethod
    def nx_to_network(nx_graph):
        """
        Convert a NetworkX graph into our simulator Network.
        """

        network = Network()

        # Add nodes
        for node in nx_graph.nodes():
            network.add_node(node)

        # Add edges
        for u, v in nx_graph.edges():
            network.add_edge(u, v)

        return network

    # =========================================================
    # Basic Graph Families
    # =========================================================

    @staticmethod
    def path_graph(n):

        G = nx.path_graph(n)

        return GraphGenerator.nx_to_network(G)

    @staticmethod
    def cycle_graph(n):

        G = nx.cycle_graph(n)

        return GraphGenerator.nx_to_network(G)

    @staticmethod
    def star_graph(n):

        """
        Creates star graph with n+1 total nodes.
        Center node = 0
        """

        G = nx.star_graph(n)

        return GraphGenerator.nx_to_network(G)

    @staticmethod
    def complete_graph(n):

        G = nx.complete_graph(n)

        return GraphGenerator.nx_to_network(G)

    # =========================================================
    # Grid Graphs
    # =========================================================

    @staticmethod
    def grid_graph(rows, cols):
        """
        2D grid graph.

        Nodes relabeled to integers for simulator simplicity.
        """

        G = nx.grid_2d_graph(rows, cols)

        # Convert tuple labels -> integers
        mapping = {
            node: idx
            for idx, node in enumerate(G.nodes())
        }

        G = nx.relabel_nodes(G, mapping)

        return GraphGenerator.nx_to_network(G)

    # =========================================================
    # Random Graphs
    # =========================================================

    @staticmethod
    def erdos_renyi_graph(n, p, seed=None):
        """
        Erdős–Rényi random graph G(n,p).
        """

        G = nx.erdos_renyi_graph(
            n=n,
            p=p,
            seed=seed
        )

        return GraphGenerator.nx_to_network(G)

    @staticmethod
    def barabasi_albert_graph(n, m, seed=None):
        """
        Scale-free graph using preferential attachment.
        """

        G = nx.barabasi_albert_graph(
            n=n,
            m=m,
            seed=seed
        )

        return GraphGenerator.nx_to_network(G)

    @staticmethod
    def watts_strogatz_graph(
        n,
        k,
        p,
        seed=None
    ):
        """
        Small-world graph.
        """

        G = nx.watts_strogatz_graph(
            n=n,
            k=k,
            p=p,
            seed=seed
        )

        return GraphGenerator.nx_to_network(G)
# utils/metrics.py

from itertools import combinations

from utils.validators import DominatingSetValidator


class Metrics:
    """
    Metrics and evaluation utilities for
    dominating-set experiments.
    """

    # =========================================================
    # Basic Metrics
    # =========================================================

    @staticmethod
    def dominating_set_size(dominating_set):
        """
        Size of dominating set.
        """

        return len(dominating_set)

    @staticmethod
    def domination_ratio(network, dominating_set):
        """
        Fraction of nodes selected.
        """

        n = len(network.nodes)

        if n == 0:
            return 0.0

        return len(dominating_set) / n

    # =========================================================
    # Communication Metrics
    # =========================================================

    @staticmethod
    def rounds_used(network):
        """
        Number of synchronous rounds executed.
        """

        return network.get_round()

    @staticmethod
    def total_messages(network):
        """
        Total messages sent.
        """

        return network.get_total_messages_sent()

    @staticmethod
    def total_bytes(network):
        """
        Total communication volume.
        """

        return network.get_total_bytes_sent()

    @staticmethod
    def average_message_size(network):
        """
        Average serialized message size.
        """

        total_messages = network.get_total_messages_sent()

        if total_messages == 0:
            return 0.0

        return (
            network.get_total_bytes_sent()
            / total_messages
        )

    # =========================================================
    # Approximation Metrics
    # =========================================================

    @staticmethod
    def approximation_ratio(
        network,
        dominating_set,
        optimal_size
    ):
        """
        Compute approximation ratio.

        ratio = |S| / |OPT|
        """

        if optimal_size == 0:
            return float("inf")

        return len(dominating_set) / optimal_size

    # =========================================================
    # Exact Optimal DS (Small Graphs Only)
    # =========================================================

    @staticmethod
    def brute_force_minimum_dominating_set(
        network,
        max_nodes=20
    ):
        """
        Compute exact minimum dominating set.

        WARNING:
        Exponential-time algorithm.

        Intended only for small graphs.
        """

        nodes = list(network.nodes.keys())

        n = len(nodes)

        # ==========================================
        # Safety Guardrail
        # ==========================================

        if n > max_nodes:

            raise ValueError(
                f"Brute-force dominating set disabled "
                f"for n={n}. "
                f"Maximum allowed size is {max_nodes}."
            )

        # ==========================================
        # Exhaustive Search
        # ==========================================

        for r in range(1, n + 1):

            for subset in combinations(nodes, r):

                subset = set(subset)

                if DominatingSetValidator.is_dominating_set(
                    network,
                    subset
                ):

                    return subset

        return set()

    # =========================================================
    # Experiment Summary
    # =========================================================

    @staticmethod
    def summarize_experiment(
        network,
        dominating_set,
        optimal_set=None
    ):
        """
        Generate experiment summary dictionary.
        """

        summary = {}

        # ======================================
        # Graph Statistics
        # ======================================

        summary["num_nodes"] = len(network.nodes)

        total_degree = sum(
            len(node.neighbors)
            for node in network.nodes.values()
        )

        summary["num_edges"] = total_degree // 2

        summary["average_degree"] = (
            total_degree / len(network.nodes)
            if len(network.nodes) > 0 else 0
        )

        # ======================================
        # Dominating Set Statistics
        # ======================================

        summary["dominating_set_size"] = len(
            dominating_set
        )

        summary["domination_ratio"] = (
            Metrics.domination_ratio(
                network,
                dominating_set
            )
        )

        summary["is_valid"] = (
            DominatingSetValidator.is_dominating_set(
                network,
                dominating_set
            )
        )

        # ======================================
        # Communication Statistics
        # ======================================

        summary["rounds"] = (
            Metrics.rounds_used(network)
        )

        summary["messages"] = (
            Metrics.total_messages(network)
        )

        summary["bytes"] = (
            Metrics.total_bytes(network)
        )

        summary["avg_message_size"] = (
            Metrics.average_message_size(network)
        )

        # ======================================
        # Approximation Statistics
        # ======================================

        if optimal_set is not None:

            summary["optimal_size"] = len(optimal_set)

            summary["approximation_ratio"] = (
                len(dominating_set)
                / len(optimal_set)
            )

        return summary

    # =========================================================
    # Pretty Printing
    # =========================================================

    @staticmethod
    def print_summary(summary):
        """
        Pretty-print experiment summary.
        """

        print("\n=== Experiment Summary ===")

        for key, value in summary.items():

            print(f"{key}: {value}")
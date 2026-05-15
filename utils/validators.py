# utils/validators.py


class DominatingSetValidator:
    """
    Utilities for validating dominating sets.
    """

    # =========================================================
    # Core Validation
    # =========================================================

    @staticmethod
    def is_dominating_set(network, dominating_set):
        """
        Check whether dominating_set is a valid dominating set.

        Parameters
        ----------
        network : Network
            Our simulator network

        dominating_set : set[int]
            Candidate dominating set

        Returns
        -------
        bool
        """

        all_nodes = set(network.nodes.keys())

        covered = set()

        for node_id in dominating_set:

            # Node dominates itself
            covered.add(node_id)

            # Node dominates neighbors
            covered.update(
                network.nodes[node_id].neighbors
            )

        return covered == all_nodes

    # =========================================================
    # Coverage Analysis
    # =========================================================

    @staticmethod
    def get_uncovered_nodes(network, dominating_set):
        """
        Return nodes not dominated by the set.
        """

        covered = set()

        for node_id in dominating_set:

            covered.add(node_id)

            covered.update(
                network.nodes[node_id].neighbors
            )

        all_nodes = set(network.nodes.keys())

        return all_nodes - covered

    @staticmethod
    def get_covered_nodes(network, dominating_set):
        """
        Return all dominated nodes.
        """

        covered = set()

        for node_id in dominating_set:

            covered.add(node_id)

            covered.update(
                network.nodes[node_id].neighbors
            )

        return covered

    # =========================================================
    # Node-Level Checks
    # =========================================================

    @staticmethod
    def is_node_covered(network, dominating_set, node_id):
        """
        Check whether a specific node is dominated.
        """

        if node_id in dominating_set:
            return True

        neighbors = network.nodes[node_id].neighbors

        for nbr in neighbors:

            if nbr in dominating_set:
                return True

        return False

    @staticmethod
    def dominating_neighbors(
        network,
        dominating_set,
        node_id
    ):
        """
        Return dominating neighbors for a node.
        """

        dominators = []

        if node_id in dominating_set:
            dominators.append(node_id)

        for nbr in network.nodes[node_id].neighbors:

            if nbr in dominating_set:
                dominators.append(nbr)

        return dominators

    # =========================================================
    # Statistics
    # =========================================================

    @staticmethod
    def domination_ratio(network, dominating_set):
        """
        Fraction of nodes in dominating set.
        """

        n = len(network.nodes)

        if n == 0:
            return 0.0

        return len(dominating_set) / n

    @staticmethod
    def domination_summary(network, dominating_set):
        """
        Return useful domination statistics.
        """

        covered = DominatingSetValidator.get_covered_nodes(
            network,
            dominating_set
        )

        uncovered = DominatingSetValidator.get_uncovered_nodes(
            network,
            dominating_set
        )

        return {
            "network_nodes": len(network.nodes),
            "dominating_set_size": len(dominating_set),
            "covered_nodes": len(covered),
            "uncovered_nodes": len(uncovered),
            "is_valid": len(uncovered) == 0,
            "domination_ratio":
                len(dominating_set) / len(network.nodes)
                if len(network.nodes) > 0 else 0.0
        }

    # =========================================================
    # Debugging Helper
    # =========================================================

    @staticmethod
    def print_validation_report(
        network,
        dominating_set
    ):
        """
        Pretty-print validation details.
        """

        summary = (
            DominatingSetValidator.domination_summary(
                network,
                dominating_set
            )
        )

        print("\n=== Dominating Set Validation ===")

        print(f"Dominating Set: {sorted(dominating_set)}")

        for key, value in summary.items():

            print(f"{key}: {value}")

        if not summary["is_valid"]:

            uncovered = (
                DominatingSetValidator.get_uncovered_nodes(
                    network,
                    dominating_set
                )
            )

            print(f"Uncovered Nodes: {sorted(uncovered)}")
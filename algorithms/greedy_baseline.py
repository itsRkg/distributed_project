# algorithms/greedy_baseline.py

from utils.validators import DominatingSetValidator


class GreedyDominatingSet:
    """
    Centralized greedy approximation algorithm
    for dominating set.

    Strategy:
    Repeatedly choose the node that covers
    the maximum number of currently uncovered nodes.
    """

    @staticmethod
    def run(network, verbose=False):
        """
        Compute greedy dominating set.

        Parameters
        ----------
        network : Network
            Simulator network

        verbose : bool
            Print step-by-step progress

        Returns
        -------
        set[int]
            Dominating set
        """

        all_nodes = set(network.nodes.keys())

        uncovered = set(all_nodes)

        dominating_set = set()

        iteration = 0

        # ==========================================
        # Main Greedy Loop
        # ==========================================

        while uncovered:

            best_node = None
            best_coverage = set()

            # ======================================
            # Evaluate Every Node
            # ======================================

            for node_id, node in network.nodes.items():

                # Closed neighborhood:
                # node + neighbors
                coverage = {node_id} | set(node.neighbors)

                # Only count uncovered nodes
                new_coverage = coverage & uncovered

                if len(new_coverage) > len(best_coverage):

                    best_node = node_id
                    best_coverage = new_coverage

            # ======================================
            # Safety Check
            # ======================================

            if best_node is None:

                raise RuntimeError(
                    "Greedy algorithm failed to find "
                    "a covering node."
                )

            # ======================================
            # Select Best Node
            # ======================================

            dominating_set.add(best_node)

            uncovered -= best_coverage

            if verbose:

                print(f"\nIteration {iteration}")

                print(f"Selected Node: {best_node}")

                print(
                    f"Newly Covered Nodes: "
                    f"{sorted(best_coverage)}"
                )

                print(
                    f"Remaining Uncovered: "
                    f"{sorted(uncovered)}"
                )

            iteration += 1

        # ==========================================
        # Final Validation
        # ==========================================

        if not DominatingSetValidator.is_dominating_set(
            network,
            dominating_set
        ):

            raise RuntimeError(
                "Generated set is not a valid "
                "dominating set."
            )

        return dominating_set
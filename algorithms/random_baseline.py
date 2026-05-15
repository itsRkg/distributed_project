# algorithms/random_baseline.py

import math
import random

from utils.validators import (
    DominatingSetValidator
)


class RandomBaselineDS:

    DOMINATOR_MSG = "DOMINATOR"

    # =========================================================
    # Initialization
    # =========================================================

    @staticmethod
    def initialize(network):

        max_degree = max(
            len(node.neighbors)
            for node in network.nodes.values()
        )

        for node_id, node in network.nodes.items():

            node.set_state(
                "dominated",
                False
            )

            node.set_state(
                "in_dominating_set",
                False
            )

            node.set_state(
                "degree",
                len(node.neighbors)
            )

        return max_degree

    # =========================================================
    # Random Node Selection
    # =========================================================

    @staticmethod
    def random_selection(
        network,
        max_degree,
        c=1.0,
        seed=None,
        verbose=False
    ):

        if seed is not None:
            random.seed(seed)

        selected = set()

        for node_id, node in network.nodes.items():

            degree = node.get_state("degree")

            # Degree-aware probability
            probability = min(
                1.0,
                c * math.log(max_degree + 1)
                / (degree + 1)
            )

            r = random.random()

            if r < probability:

                node.set_state(
                    "in_dominating_set",
                    True
                )

                selected.add(node_id)

                if verbose:

                    print(
                        f"Node {node_id} selected "
                        f"(p={probability:.3f}, "
                        f"r={r:.3f})"
                    )

        return selected

    # =========================================================
    # Broadcast Dominator Status
    # =========================================================

    @staticmethod
    def propagate_domination(
        network,
        dominating_set
    ):

        current_round = network.get_round()

        # ======================================
        # Send Phase
        # ======================================

        for node_id in dominating_set:

            node = network.nodes[node_id]

            # Self dominated
            node.set_state(
                "dominated",
                True
            )

            for nbr in node.neighbors:

                node.queue_message(
                    receiver=nbr,
                    payload={
                        "type":
                            RandomBaselineDS
                            .DOMINATOR_MSG,

                        "dominator":
                            node_id
                    },
                    current_round=current_round
                )

        # ======================================
        # Communication Round
        # ======================================

        network.run_round()

        # ======================================
        # Receive Phase
        # ======================================

        for node in network.nodes.values():

            msgs = node.get_messages()

            for msg in msgs:

                payload = msg.payload

                if payload["type"] != (
                    RandomBaselineDS
                    .DOMINATOR_MSG
                ):
                    continue

                node.set_state(
                    "dominated",
                    True
                )

    # =========================================================
    # Repair Uncovered Nodes
    # =========================================================

    @staticmethod
    def repair_uncovered_nodes(
        network,
        dominating_set,
        verbose=False
    ):

        for node_id, node in network.nodes.items():

            if not node.get_state("dominated"):

                dominating_set.add(node_id)

                node.set_state(
                    "in_dominating_set",
                    True
                )

                node.set_state(
                    "dominated",
                    True
                )

                # dominate neighbors
                for nbr in node.neighbors:

                    network.nodes[nbr].set_state(
                        "dominated",
                        True
                    )

                if verbose:

                    print(
                        f"Repair step added "
                        f"node {node_id}"
                    )

    # =========================================================
    # Main Algorithm
    # =========================================================

    @staticmethod
    def run(
        network,
        c=1.0,
        seed=None,
        verbose=False
    ):

        max_degree = (
            RandomBaselineDS.initialize(
                network
            )
        )

        # ======================================
        # Randomized Selection
        # ======================================

        dominating_set = (
            RandomBaselineDS.random_selection(
                network,
                max_degree,
                c=c,
                seed=seed,
                verbose=verbose
            )
        )

        # ======================================
        # Local Domination Propagation
        # ======================================

        RandomBaselineDS.propagate_domination(
            network,
            dominating_set
        )

        # ======================================
        # Repair Remaining Nodes
        # ======================================

        RandomBaselineDS.repair_uncovered_nodes(
            network,
            dominating_set,
            verbose=verbose
        )

        # ======================================
        # Final Validation
        # ======================================

        if not (
            DominatingSetValidator
            .is_dominating_set(
                network,
                dominating_set
            )
        ):

            raise RuntimeError(
                "Invalid dominating set."
            )

        return dominating_set
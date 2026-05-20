# algorithms/randomized_ds.py
# paper inspired algorithm

import math
import random

from utils.validators import (
    DominatingSetValidator
)


class RandomizedDominatingSet:

    CANDIDATE_MSG = "DS_CANDIDATE"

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
                "active",
                True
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
    # Completion Check
    # =========================================================

    @staticmethod
    def all_dominated(network):

        for node in network.nodes.values():

            if not node.get_state(
                "dominated"
            ):
                return False

        return True

    # =========================================================
    # Candidate Selection
    # =========================================================

    @staticmethod
    def choose_candidates(
        network,
        max_degree,
        c=1.0,
        seed=None
    ):

        if seed is not None:
            random.seed(seed)

        candidates = set()

        for node_id, node in network.nodes.items():

            if not node.get_state("active"):
                continue

            degree = node.get_state(
                "degree"
            )

            # Degree-aware probability
            probability = min(
                1.0,
                c * (degree + 1) / (max_degree + 1)
            )

            if random.random() < probability:

                candidates.add(node_id)

        return candidates

    # =========================================================
    # Broadcast Candidate Status
    # =========================================================

    @staticmethod
    def exchange_candidates(
        network,
        candidates
    ):

        current_round = network.get_round()

        for node_id in candidates:

            node = network.nodes[node_id]

            degree = node.get_state(
                "degree"
            )

            for nbr in node.neighbors:

                node.queue_message(
                    receiver=nbr,
                    payload={
                        "type":
                            RandomizedDominatingSet
                            .CANDIDATE_MSG,

                        "candidate":
                            node_id,

                        "degree":
                            degree
                    },
                    current_round=current_round
                )

        network.run_round()

    # =========================================================
    # Conflict Resolution
    # =========================================================

    @staticmethod
    def resolve_candidates(
        network,
        candidates,
        verbose=False
    ):

        winners = set()

        for node_id in candidates:

            node = network.nodes[node_id]

            if not node.get_state("active"):
                continue

            my_degree = node.get_state(
                "degree"
            )

            msgs = node.get_messages()

            defeated = False

            for msg in msgs:

                payload = msg.payload

                if payload["type"] != (
                    RandomizedDominatingSet
                    .CANDIDATE_MSG
                ):
                    continue

                other = payload["candidate"]

                other_degree = payload["degree"]

                # Higher degree wins
                if other_degree > my_degree:

                    defeated = True
                    break

                # Tie-break by node ID
                if (
                    other_degree == my_degree
                    and other > node_id
                ):

                    defeated = True
                    break

            if not defeated:

                winners.add(node_id)

        # ======================================
        # Apply Winners
        # ======================================

        for node_id in winners:

            node = network.nodes[node_id]

            node.set_state(
                "in_dominating_set",
                True
            )

            node.set_state(
                "dominated",
                True
            )

            node.set_state(
                "active",
                False
            )

            # dominate neighbors
            for nbr in node.neighbors:

                nbr_node = network.nodes[nbr]

                nbr_node.set_state(
                    "dominated",
                    True
                )

                nbr_node.set_state(
                    "active",
                    False
                )

        if verbose and winners:

            print(
                f"Winners: "
                f"{sorted(winners)}"
            )

        return winners

    # =========================================================
    # Repair Remaining Nodes
    # =========================================================

    @staticmethod
    def repair_phase(
        network,
        dominating_set,
        verbose=False
    ):

        for node_id, node in network.nodes.items():

            if not node.get_state(
                "dominated"
            ):

                dominating_set.add(node_id)

                node.set_state(
                    "in_dominating_set",
                    True
                )

                node.set_state(
                    "dominated",
                    True
                )

                for nbr in node.neighbors:

                    network.nodes[nbr].set_state(
                        "dominated",
                        True
                    )

                if verbose:

                    print(
                        f"Repair added "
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
        """"
        1. Active nodes randomly become candidates.
        2. Candidate nodes announce themselves to neighbors.
        3. Neighboring candidates resolve conflicts.
        4. Winners join the dominating set.
        5. Winners dominate themselves and their neighbors.
        6. Repeat until all nodes are dominated.
        7. Repair any leftover uncovered nodes.
        """
        max_degree = (
            RandomizedDominatingSet.initialize(
                network
            )
        )

        dominating_set = set()

        iteration = 0

        while not (
            RandomizedDominatingSet.all_dominated(
                network
            )
        ):

            if verbose:

                print(
                    f"\n{'='*60}"
                )

                print(
                    f"Randomized DS Iteration "
                    f"{iteration}"
                )

                print(
                    f"{'='*60}"
                )

            # ==================================
            # Candidate Selection
            # ==================================

            candidates = (
                RandomizedDominatingSet
                .choose_candidates(
                    network,
                    max_degree,
                    c=c,
                    seed=(
                        None
                        if seed is None
                        else seed + iteration
                    )
                )
            )

            # ==================================
            # Candidate Exchange
            # ==================================

            RandomizedDominatingSet.exchange_candidates(
                network,
                candidates
            )

            # ==================================
            # Conflict Resolution
            # ==================================

            winners = (
                RandomizedDominatingSet
                .resolve_candidates(
                    network,
                    candidates,
                    verbose=verbose
                )
            )

            dominating_set.update(winners)

            iteration += 1

            # Safety guard
            if iteration > 100:

                raise RuntimeError(
                    "Algorithm exceeded "
                    "100 iterations."
                )

        # ======================================
        # Repair Phase
        # ======================================

        RandomizedDominatingSet.repair_phase(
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
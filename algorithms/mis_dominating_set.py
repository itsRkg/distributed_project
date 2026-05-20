# algorithms/mis_dominating_set.py

import random

from utils.validators import (
    DominatingSetValidator
)


class MISDominatingSet:

    PRIORITY_MSG = "MIS_PRIORITY"

    # =========================================================
    # Initialization
    # =========================================================

    @staticmethod
    def initialize(network):

        for node_id, node in network.nodes.items():

            node.set_state(
                "active",
                True
            )

            node.set_state(
                "in_mis",
                False
            )

            node.set_state(
                "priority",
                None
            )

    # =========================================================
    # Check Completion
    # =========================================================

    @staticmethod
    def all_inactive(network):

        for node in network.nodes.values():

            if node.get_state("active"):
                return False

        return True

    # =========================================================
    # Generate Random Priorities
    # =========================================================

    @staticmethod
    def assign_priorities(
        network,
        seed=None
    ):

        if seed is not None:
            random.seed(seed)

        for node in network.nodes.values():

            if not node.get_state("active"):
                continue

            node.set_state(
                "priority",
                random.random()
            )

    # =========================================================
    # Exchange Priorities
    # =========================================================

    @staticmethod
    def exchange_priorities(network):

        current_round = network.get_round()

        # ======================================
        # Send Phase
        # ======================================

        for node_id, node in network.nodes.items():

            if not node.get_state("active"):
                continue

            priority = node.get_state(
                "priority"
            )

            for nbr in node.neighbors:

                node.queue_message(
                    receiver=nbr,
                    payload={
                        "type":
                            MISDominatingSet
                            .PRIORITY_MSG,

                        "sender":
                            node_id,

                        "priority":
                            priority
                    },
                    current_round=current_round
                )

        # ======================================
        # Communication Round
        # ======================================

        network.run_round()

    # =========================================================
    # Local Winner Detection
    # =========================================================

    @staticmethod
    def choose_mis_nodes(
        network,
        verbose=False
    ):

        selected_this_round = set()

        for node_id, node in network.nodes.items():

            if not node.get_state("active"):
                continue

            my_priority = node.get_state(
                "priority"
            )

            msgs = node.get_messages()

            local_max = True

            for msg in msgs:

                payload = msg.payload

                if payload["type"] != (
                    MISDominatingSet
                    .PRIORITY_MSG
                ):
                    continue

                nbr_priority = payload[
                    "priority"
                ]

                # Strictly larger wins
                if nbr_priority > my_priority:

                    local_max = False
                    break

                # Tie-breaking by node ID
                if (
                    nbr_priority == my_priority
                    and
                    payload["sender"] > node_id
                ):

                    local_max = False
                    break

            if local_max:

                selected_this_round.add(
                    node_id
                )

        # ======================================
        # Apply MIS Membership
        # ======================================

        for node_id in selected_this_round:

            node = network.nodes[node_id]

            node.set_state(
                "in_mis",
                True
            )

            node.set_state(
                "active",
                False
            )

            # neighbors become inactive
            for nbr in node.neighbors:

                network.nodes[nbr].set_state(
                    "active",
                    False
                )

        if verbose and selected_this_round:

            print(
                f"Selected MIS nodes: "
                f"{sorted(selected_this_round)}"
            )

        return selected_this_round

    # =========================================================
    # Main Algorithm
    # =========================================================

    @staticmethod
    def run(
        network,
        seed=None,
        verbose=False
    ):
        """
        1. Active nodes generate random priorities.
        2. Active nodes send priorities to neighbors.
        3. A node joins MIS if its priority is locally maximum.
        4. Selected nodes become inactive.
        5. Their neighbors also become inactive.
        6. Repeat until no active nodes remain.
        """

        MISDominatingSet.initialize(
            network
        )

        iteration = 0

        dominating_set = set()

        while not (
            MISDominatingSet.all_inactive(
                network
            )
        ):

            if verbose:

                print(
                    f"\n{'='*60}"
                )

                print(
                    f"MIS Iteration "
                    f"{iteration}"
                )

                print(
                    f"{'='*60}"
                )

            # ==================================
            # Random Priorities
            # ==================================

            MISDominatingSet.assign_priorities(
                network,
                seed=(
                    None
                    if seed is None
                    else seed + iteration
                )
            )

            # ==================================
            # Neighbor Exchange
            # ==================================

            MISDominatingSet.exchange_priorities(
                network
            )

            # ==================================
            # Select Local Winners
            # ==================================

            selected = (
                MISDominatingSet.choose_mis_nodes(
                    network,
                    verbose=verbose
                )
            )

            dominating_set.update(selected)

            iteration += 1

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
                "MIS did not produce "
                "valid dominating set."
            )

        return dominating_set
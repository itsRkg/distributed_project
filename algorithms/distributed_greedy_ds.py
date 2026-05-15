# algorithms/distributed_greedy_ds.py

from algorithms.leader_election import (
    LeaderElection
)

from algorithms.flooding import (
    Flooding
)

from utils.validators import (
    DominatingSetValidator
)


class DistributedGreedyDS:

    REPORT_TYPE = "COVERAGE_REPORT"

    SELECT_TYPE = "SELECT_NODE"

    # =========================================================
    # Initialization
    # =========================================================

    @staticmethod
    def initialize(network):

        Flooding.initialize(network)

        for node_id, node in network.nodes.items():

            node.set_state(
                "dominated",
                False
            )

            node.set_state(
                "in_dominating_set",
                False
            )

    # =========================================================
    # Local Coverage
    # =========================================================

    @staticmethod
    def local_coverage(
        network,
        node_id
    ):

        node = network.nodes[node_id]

        coverage = set()

        # Self
        if not node.get_state("dominated"):

            coverage.add(node_id)

        # Neighbors
        for nbr in node.neighbors:

            nbr_node = network.nodes[nbr]

            if not nbr_node.get_state(
                "dominated"
            ):

                coverage.add(nbr)

        return coverage

    # =========================================================
    # Domination Update
    # =========================================================

    @staticmethod
    def apply_domination(
        network,
        selected_node
    ):

        network.nodes[selected_node].set_state(
            "dominated",
            True
        )

        for nbr in network.nodes[
            selected_node
        ].neighbors:

            network.nodes[nbr].set_state(
                "dominated",
                True
            )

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
    # Flood Coverage Reports
    # =========================================================

    @staticmethod
    def flood_coverage_reports(
        network,
        iteration
    ):

        # IMPORTANT:
        # Clear old flooding payloads
        Flooding.clear_payloads(network)

        for node_id in network.nodes:

            coverage = (
                DistributedGreedyDS.local_coverage(
                    network,
                    node_id
                )
            )

            payload = {
                "type":
                    DistributedGreedyDS.REPORT_TYPE,

                "reporter":
                    node_id,

                "coverage_nodes":
                    list(coverage),

                "coverage_size":
                    len(coverage)
            }

            flood_id = (
                f"coverage_"
                f"{iteration}_"
                f"{node_id}"
            )

            Flooding.initiate_flood(
                network=network,
                source=node_id,
                flood_id=flood_id,
                payload=payload
            )

        Flooding.run_until_complete(
            network
        )

    # =========================================================
    # Leader Selects Best Node
    # =========================================================

    @staticmethod
    def leader_select_node(
        network,
        leader
    ):

        leader_node = network.nodes[leader]

        payloads = Flooding.get_payloads(
            leader_node
        )

        best_node = None

        best_coverage = set()

        processed_reporters = set()

        for payload in payloads:

            if payload["type"] != (
                DistributedGreedyDS.REPORT_TYPE
            ):
                continue

            reporter = payload["reporter"]

            # Avoid duplicate reports
            if reporter in processed_reporters:
                continue

            processed_reporters.add(
                reporter
            )

            coverage_nodes = set(
                payload["coverage_nodes"]
            )

            if len(coverage_nodes) > len(
                best_coverage
            ):

                best_node = reporter

                best_coverage = coverage_nodes

        if best_node is None:

            raise RuntimeError(
                "Leader failed to choose node."
            )

        return best_node, best_coverage

    # =========================================================
    # Flood Selection
    # =========================================================

    @staticmethod
    def flood_selection(
        network,
        leader,
        selected_node,
        iteration
    ):

        payload = {
            "type":
                DistributedGreedyDS.SELECT_TYPE,

            "selected_node":
                selected_node
        }

        flood_id = (
            f"selection_{iteration}"
        )

        Flooding.initiate_flood(
            network=network,
            source=leader,
            flood_id=flood_id,
            payload=payload
        )

        Flooding.run_until_complete(
            network
        )

    # =========================================================
    # One Iteration
    # =========================================================

    @staticmethod
    def run_iteration(
        network,
        leader,
        iteration,
        verbose=False
    ):

        # ======================================
        # Gather Reports
        # ======================================

        DistributedGreedyDS.flood_coverage_reports(
            network,
            iteration
        )

        # ======================================
        # Leader Chooses Node
        # ======================================

        selected_node, coverage = (
            DistributedGreedyDS.leader_select_node(
                network,
                leader
            )
        )

        # ======================================
        # Broadcast Selection
        # ======================================

        DistributedGreedyDS.flood_selection(
            network,
            leader,
            selected_node,
            iteration
        )

        # ======================================
        # Apply Domination
        # ======================================

        DistributedGreedyDS.apply_domination(
            network,
            selected_node
        )

        network.nodes[
            selected_node
        ].set_state(
            "in_dominating_set",
            True
        )

        if verbose:

            print(
                f"\nSelected Node: "
                f"{selected_node}"
            )

            print(
                f"Coverage: "
                f"{sorted(coverage)}"
            )

        return selected_node

    # =========================================================
    # Main Algorithm
    # =========================================================

    @staticmethod
    def run(
        network,
        verbose=False
    ):

        DistributedGreedyDS.initialize(
            network
        )

        # ======================================
        # Leader Election
        # ======================================

        leader = LeaderElection.run(
            network,
            verbose=verbose
        )

        if verbose:

            print(
                f"\nLeader Elected: "
                f"{leader}"
            )

        dominating_set = set()

        iteration = 0

        # ======================================
        # Main Loop
        # ======================================

        while not (
            DistributedGreedyDS.all_dominated(
                network
            )
        ):

            if verbose:

                print(
                    f"\n{'='*60}"
                )

                print(
                    f"Distributed Greedy "
                    f"Iteration {iteration}"
                )

                print(
                    f"{'='*60}"
                )

            selected = (
                DistributedGreedyDS.run_iteration(
                    network,
                    leader,
                    iteration,
                    verbose=verbose
                )
            )

            dominating_set.add(selected)

            iteration += 1

        # ======================================
        # Final Validation
        # ======================================

        if not (
            DominatingSetValidator.is_dominating_set(
                network,
                dominating_set
            )
        ):

            raise RuntimeError(
                "Invalid dominating set produced."
            )

        return dominating_set
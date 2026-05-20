# algorithms/leader_election.py

class LeaderElection:
    """
    Distributed flooding-based minimum-ID leader election.
    """

    MSG_TYPE = "LEADER_ELECTION"

    @staticmethod
    def initialize(network):
        """
        Initialize election state at each node.
        """

        for node_id, node in network.nodes.items():

            # Initially each node believes itself
            # to be the minimum ID.
            node.set_state("min_id_seen", node_id)

            # Track whether updated in current round
            node.set_state("updated", True)

    # =========================================================
    # One Distributed Round
    # =========================================================

    @staticmethod
    def run_round(network):
        """
        Execute one leader-election round.
        """

        current_round = network.get_round()

        # ==========================================
        # Send Phase
        # ==========================================

        for node_id, node in network.nodes.items():

            current_min = node.get_state("min_id_seen")

            for nbr in node.neighbors:

                node.queue_message(
                    receiver=nbr,
                    payload={
                        "type": LeaderElection.MSG_TYPE,
                        "min_id": current_min
                    },
                    current_round=current_round
                )

        # ==========================================
        # Execute Communication Round
        # ==========================================

        network.run_round()

        # ==========================================
        # Receive / Update Phase
        # ==========================================

        any_update = False

        for node_id, node in network.nodes.items():

            msgs = node.get_messages()

            current_min = node.get_state("min_id_seen")

            updated = False

            for msg in msgs:

                payload = msg.payload

                if payload["type"] != LeaderElection.MSG_TYPE:
                    continue

                received_min = payload["min_id"]

                if received_min < current_min:

                    current_min = received_min

                    updated = True
                    any_update = True

            node.set_state("min_id_seen", current_min)
            node.set_state("updated", updated)

        return any_update

    # =========================================================
    # Full Election
    # =========================================================

    @staticmethod
    def run(network, verbose=False):
        """
        Run leader election to convergence.

        Returns
        -------
        leader_id : int
        """

        LeaderElection.initialize(network)

        rounds = 0

        while True:

            if verbose:

                print(f"\n=== Election Round {rounds} ===")

                for node_id, node in network.nodes.items():

                    print(
                        f"Node {node_id}: "
                        f"min_id_seen="
                        f"{node.get_state('min_id_seen')}"
                    )

            changed = LeaderElection.run_round(network)

            rounds += 1

            if not changed:
                break

        # ==========================================
        # Final Leader
        # ==========================================

        elected_ids = {
            node.get_state("min_id_seen")
            for node in network.nodes.values()
        }

        if len(elected_ids) != 1:

            raise RuntimeError(
                "Leader election did not converge to "
                f"a single leader: {sorted(elected_ids)}"
            )

        leader = next(iter(elected_ids))

        # Store final leader at every node
        for node in network.nodes.values():

            node.set_state("leader", leader)

        if verbose:

            print("\n=== Election Complete ===")

            print(f"Leader Elected: {leader}")

            print(f"Rounds Used: {rounds}")

        return leader

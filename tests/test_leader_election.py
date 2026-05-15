# tests/test_leader_election.py

from utils.graph_generator import GraphGenerator
from algorithms.leader_election import (
    LeaderElection
)


def run_test(network, name):

    print(f"\n{'='*60}")
    print(f"Testing Leader Election: {name}")
    print(f"{'='*60}")

    leader = LeaderElection.run(
        network,
        verbose=True
    )

    print("\n=== Final Node States ===")

    for node_id, node in network.nodes.items():

        print(
            f"Node {node_id}: "
            f"leader={node.get_state('leader')}"
        )

    print(f"\nLeader Elected: {leader}")

    print(
        f"Total Messages Sent: "
        f"{network.get_total_messages_sent()}"
    )

    print(
        f"Rounds Used: "
        f"{network.get_round()}"
    )


def main():

    # ==========================================
    # Path Graph
    # ==========================================

    path_net = GraphGenerator.path_graph(6)

    run_test(path_net, "Path Graph")

    # ==========================================
    # Cycle Graph
    # ==========================================

    cycle_net = GraphGenerator.cycle_graph(6)

    run_test(cycle_net, "Cycle Graph")

    # ==========================================
    # Random Graph
    # ==========================================

    random_net = (
        GraphGenerator.erdos_renyi_graph(
            n=8,
            p=0.35,
            seed=42
        )
    )

    run_test(random_net, "Random Graph")


if __name__ == "__main__":
    main()
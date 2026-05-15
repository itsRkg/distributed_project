# tests/test_flooding.py

from utils.graph_generator import GraphGenerator
from algorithms.flooding import Flooding


def run_test(network, name):

    print(f"\n{'='*60}")
    print(f"Testing Flooding: {name}")
    print(f"{'='*60}")

    Flooding.initialize(network)

    Flooding.initiate_flood(
        network=network,
        source=0,
        flood_id="test_flood",
        payload={
            "message": "HELLO_NETWORK"
        }
    )

    Flooding.run_until_complete(network)

    print("\n=== Delivered Payloads ===")

    for node_id, node in network.nodes.items():

        payloads = Flooding.get_payloads(node)

        print(f"\nNode {node_id}:")

        for p in payloads:
            print(p)

    print("\n=== Statistics ===")

    print(
        f"Rounds Used: "
        f"{network.get_round()}"
    )

    print(
        f"Messages Sent: "
        f"{network.get_total_messages_sent()}"
    )


def main():

    path_net = GraphGenerator.path_graph(6)

    run_test(path_net, "Path Graph")

    cycle_net = GraphGenerator.cycle_graph(6)

    run_test(cycle_net, "Cycle Graph")


if __name__ == "__main__":
    main()
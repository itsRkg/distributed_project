# tests/test_network.py

from simulator.network import Network


def main():

    network = Network()

    # ==========================================
    # Create Nodes
    # ==========================================

    for i in range(4):
        network.add_node(i)

    # ==========================================
    # Create Edges
    # ==========================================

    network.add_edge(0, 1)
    network.add_edge(1, 2)
    network.add_edge(2, 3)

    print(network)

    network.print_network_state()

    # ==========================================
    # Queue Messages
    # ==========================================

    network.nodes[0].queue_message(
        receiver=1,
        payload={
            "type": "HELLO",
            "value": 111
        },
        current_round=network.get_round()
    )

    network.nodes[2].queue_message(
        receiver=3,
        payload={
            "type": "DEGREE",
            "value": 5
        },
        current_round=network.get_round()
    )

    print("\nMessages queued.")

    # ==========================================
    # Execute One Round
    # ==========================================

    network.run_round()

    print("\nAfter Round Execution:")

    network.print_network_state()

    # ==========================================
    # Read Messages
    # ==========================================

    for node_id in [1, 3]:

        msgs = network.nodes[node_id].get_messages()

        print(f"\nNode {node_id} received:")

        for msg in msgs:
            print(msg)

    # ==========================================
    # Statistics
    # ==========================================

    network.print_statistics()


if __name__ == "__main__":
    main()
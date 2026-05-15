# tests/test_scheduler.py

from simulator.network import Network
from simulator.scheduler import Scheduler


def main():

    network = Network()

    # ==========================================
    # Create Topology
    # ==========================================

    for i in range(5):
        network.add_node(i)

    network.add_edge(0, 1)
    network.add_edge(1, 2)
    network.add_edge(2, 3)
    network.add_edge(3, 4)

    scheduler = Scheduler(network)

    print(network)

    # ==========================================
    # Queue Initial Messages
    # ==========================================

    network.nodes[0].queue_message(
        receiver=1,
        payload={
            "type": "PING"
        },
        current_round=network.get_round()
    )

    network.nodes[2].queue_message(
        receiver=3,
        payload={
            "type": "STATUS",
            "value": 99
        },
        current_round=network.get_round()
    )

    # ==========================================
    # Run One Round
    # ==========================================

    scheduler.run_round(verbose=True)

    # ==========================================
    # Read Messages
    # ==========================================

    print("\n=== Received Messages ===")

    for node_id in [1, 3]:

        msgs = network.nodes[node_id].get_messages()

        print(f"\nNode {node_id}:")

        for msg in msgs:
            print(msg)

    # ==========================================
    # Summary
    # ==========================================

    scheduler.print_summary()


if __name__ == "__main__":
    main()
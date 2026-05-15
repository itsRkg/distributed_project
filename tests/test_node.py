# tests/test_node.py

from simulator.node import Node


def main():

    node0 = Node(0)
    node1 = Node(1)

    # Add neighbors
    node0.add_neighbor(1)
    node1.add_neighbor(0)

    print("Initial Nodes:")
    print(node0)
    print(node1)

    # Queue message
    node0.queue_message(
        receiver=1,
        payload={
            "type": "HELLO",
            "value": 123
        },
        current_round=0
    )

    print("\nAfter Queuing Message:")
    print(node0)

    # Simulate delivery
    msg = node0.outbox[0]
    node1.receive_message(msg)

    # Read messages
    received = node1.get_messages()

    print("\nNode1 Received:")
    for m in received:
        print(m)

    print("\nFinal Node States:")
    print(node0)
    print(node1)


if __name__ == "__main__":
    main()
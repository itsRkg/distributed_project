# simulator/network.py

import math
from collections import defaultdict

from simulator.node import Node


class Network:
    """
    Simulates a synchronous CONGEST network.
    """

    def __init__(self, max_message_bytes=None):

        # node_id -> Node object
        self.nodes = {}

        # Current synchronous round
        self.current_round = 0

        # Buffered messages for current round delivery
        self.message_buffer = []

        # Statistics
        self.total_messages_sent = 0
        self.total_bytes_sent = 0

        # Optional explicit limit
        self.explicit_message_limit = max_message_bytes

    # =========================================================
    # Node / Topology Management
    # =========================================================

    def add_node(self, node_id: int):

        if node_id in self.nodes:
            raise ValueError(f"Node {node_id} already exists")

        self.nodes[node_id] = Node(node_id)

    def add_edge(self, u: int, v: int):

        if u not in self.nodes:
            raise ValueError(f"Node {u} does not exist")

        if v not in self.nodes:
            raise ValueError(f"Node {v} does not exist")

        self.nodes[u].add_neighbor(v)
        self.nodes[v].add_neighbor(u)

    def num_nodes(self):

        return len(self.nodes)

    def num_edges(self):

        total = sum(len(node.neighbors)
                    for node in self.nodes.values())

        return total // 2

    # =========================================================
    # Message Constraints
    # =========================================================

    def max_allowed_message_size(self):
        """
        Approximate CONGEST limit.

        CONGEST allows O(log n)-bit messages.

        We approximate using bytes.
        """

        if self.explicit_message_limit is not None:
            return self.explicit_message_limit

        n = max(2, self.num_nodes())

        # Approximation:
        # log2(n) bits ≈ log2(n)/8 bytes
        # multiply by constant factor for practicality
        return max(8, math.ceil(math.log2(n)) * 4)

    # =========================================================
    # Message Collection
    # =========================================================

    def collect_outgoing_messages(self):
        """
        Collect all node outboxes into network buffer.
        """

        self.message_buffer.clear()

        # limit = self.max_allowed_message_size()

        for node in self.nodes.values():

            for msg in node.outbox:

                msg_size = msg.size_bytes()

                # if msg_size > limit:

                #     raise ValueError(
                #         f"CONGEST violation: "
                #         f"message size {msg_size} bytes "
                #         f"exceeds limit {limit} bytes"
                #     )

                self.message_buffer.append(msg)

                self.total_messages_sent += 1
                self.total_bytes_sent += msg_size

            node.clear_outbox()

    # =========================================================
    # Synchronous Delivery
    # =========================================================

    def deliver_messages(self):
        """
        Deliver all buffered messages simultaneously.
        """

        for msg in self.message_buffer:

            receiver = msg.receiver

            if receiver not in self.nodes:

                raise ValueError(
                    f"Receiver node {receiver} does not exist"
                )

            self.nodes[receiver].receive_message(msg)

        self.message_buffer.clear()

    # =========================================================
    # Round Execution
    # =========================================================

    def run_round(self):
        """
        Execute one synchronous communication round.

        Steps:
        1. Collect all outgoing messages
        2. Deliver simultaneously
        3. Increment round counter
        """

        self.collect_outgoing_messages()

        self.deliver_messages()

        self.current_round += 1

    # =========================================================
    # Statistics / Monitoring
    # =========================================================

    def get_round(self):

        return self.current_round

    def get_total_messages_sent(self):

        return self.total_messages_sent

    def get_total_bytes_sent(self):

        return self.total_bytes_sent

    def reset_statistics(self):

        self.total_messages_sent = 0
        self.total_bytes_sent = 0

    # =========================================================
    # Debugging Helpers
    # =========================================================

    def print_network_state(self):

        print(f"\n=== Network State @ Round {self.current_round} ===")

        for node_id in sorted(self.nodes):

            node = self.nodes[node_id]

            print(node)

    def print_statistics(self):

        print("\n=== Network Statistics ===")

        print(f"Rounds Executed: {self.current_round}")
        print(f"Total Messages Sent: {self.total_messages_sent}")
        print(f"Total Bytes Sent: {self.total_bytes_sent}")

    def __repr__(self):

        return (
            f"Network("
            f"nodes={self.num_nodes()}, "
            f"edges={self.num_edges()}, "
            f"round={self.current_round}"
            f")"
        )
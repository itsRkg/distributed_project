# simulator/node.py

from collections import deque
from simulator.message import Message


class Node:
    """
    Represents a single distributed node/process
    in the CONGEST model.
    """

    def __init__(self, node_id: int):

        self.node_id = node_id

        # Neighbor node IDs
        self.neighbors = set()

        # Messages received in current round
        self.inbox = deque()

        # Messages to be sent at end of round
        self.outbox = []

        # Local algorithm state
        self.state = {}

        # Statistics
        self.messages_sent = 0
        self.messages_received = 0

    # =========================================================
    # Topology Management
    # =========================================================

    def add_neighbor(self, neighbor_id: int):
        """
        Add neighboring node.
        """
        self.neighbors.add(neighbor_id)

    # =========================================================
    # Message Operations
    # =========================================================

    def queue_message(
        self,
        receiver: int,
        payload: dict,
        current_round: int
    ):
        """
        Queue outgoing message.

        Actual delivery occurs later through the network.
        """

        if receiver not in self.neighbors:
            raise ValueError(
                f"Node {receiver} is not a neighbor "
                f"of node {self.node_id}"
            )

        msg = Message(
            sender=self.node_id,
            receiver=receiver,
            payload=payload,
            round_sent=current_round
        )

        self.outbox.append(msg)
        self.messages_sent += 1

    def receive_message(self, msg: Message):
        """
        Receive incoming message.
        """

        self.inbox.append(msg)
        self.messages_received += 1

    def get_messages(self):
        """
        Retrieve all messages for this round.
        """

        messages = list(self.inbox)

        self.inbox.clear()

        return messages

    def clear_outbox(self):
        """
        Clear sent messages after network delivery.
        """

        self.outbox.clear()

    # =========================================================
    # Local State Helpers
    # =========================================================

    def set_state(self, key, value):
        self.state[key] = value

    def get_state(self, key, default=None):
        return self.state.get(key, default)

    # =========================================================
    # Debugging / Logging
    # =========================================================

    def __repr__(self):

        return (
            f"Node("
            f"id={self.node_id}, "
            f"neighbors={list(self.neighbors)}, "
            f"inbox={len(self.inbox)}, "
            f"outbox={len(self.outbox)}"
            f")"
        )
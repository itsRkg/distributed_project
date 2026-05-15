# simulator/message.py

from dataclasses import dataclass
import json


@dataclass
class Message:
    """
    Represents a message sent between two nodes
    in the CONGEST distributed model.
    """

    sender: int
    receiver: int
    payload: dict
    round_sent: int

    def size_bytes(self) -> int:
        """
        Approximate serialized message size in bytes.

        We serialize using JSON as a practical approximation
        for transmitted message size.
        """
        serialized = json.dumps(self.payload)
        return len(serialized.encode("utf-8"))

    def __repr__(self) -> str:
        return (
            f"Message("
            f"from={self.sender}, "
            f"to={self.receiver}, "
            f"payload={self.payload}, "
            f"round={self.round_sent}"
            f")"
        )
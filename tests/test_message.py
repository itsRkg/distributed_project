# tests/test_message.py

from simulator.message import Message


def main():

    msg = Message(
        sender=0,
        receiver=1,
        payload={
            "type": "HELLO",
            "value": 42
        },
        round_sent=3
    )

    print("Message:")
    print(msg)

    print("\nSerialized Size:")
    print(msg.size_bytes(), "bytes")


if __name__ == "__main__":
    main()
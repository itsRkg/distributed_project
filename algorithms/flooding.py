# algorithms/flooding.py


class Flooding:

    FLOOD_TYPE = "FLOOD"

    # =========================================================
    # Initialization
    # =========================================================

    @staticmethod
    def initialize(network):

        for node in network.nodes.values():

            # flood_id values already seen
            node.set_state("seen_floods", set())

            # delivered APPLICATION payloads
            node.set_state("flood_payloads", [])

    # =========================================================
    # Start Flood
    # =========================================================

    @staticmethod
    def initiate_flood(
        network,
        source,
        flood_id,
        payload
    ):
        """
        Start flooding from source node.

        Parameters
        ----------
        payload:
            APPLICATION payload only.
            Flooding layer wraps transport metadata internally.
        """

        source_node = network.nodes[source]

        seen = source_node.get_state("seen_floods")
        seen.add(flood_id)

        source_node.set_state(
            "seen_floods",
            seen
        )

        # IMPORTANT:
        # Store ONLY application payload.
        payloads = source_node.get_state(
            "flood_payloads"
        )

        payloads.append(payload)

        source_node.set_state(
            "flood_payloads",
            payloads
        )

        current_round = network.get_round()

        flood_packet = {
            "type": Flooding.FLOOD_TYPE,
            "flood_id": flood_id,
            "source": source,
            "payload": payload
        }

        for nbr in source_node.neighbors:

            source_node.queue_message(
                receiver=nbr,
                payload=flood_packet,
                current_round=current_round
            )

    # =========================================================
    # One Flooding Round
    # =========================================================

    @staticmethod
    def process_round(network):

        network.run_round()

        forwarded_anything = False

        for node_id, node in network.nodes.items():

            msgs = node.get_messages()

            seen = node.get_state("seen_floods")

            payloads = node.get_state(
                "flood_payloads"
            )

            for msg in msgs:

                packet = msg.payload

                # Ignore unrelated messages
                if packet["type"] != (
                    Flooding.FLOOD_TYPE
                ):
                    continue

                flood_id = packet["flood_id"]

                # Duplicate suppression
                if flood_id in seen:
                    continue

                seen.add(flood_id)

                # IMPORTANT:
                # Store ONLY application payload.
                application_payload = (
                    packet["payload"]
                )

                payloads.append(
                    application_payload
                )

                forwarded_anything = True

                # Forward flood packet
                for nbr in node.neighbors:

                    if nbr == msg.sender:
                        continue

                    node.queue_message(
                        receiver=nbr,
                        payload=packet,
                        current_round=network.get_round()
                    )

            node.set_state(
                "seen_floods",
                seen
            )

            node.set_state(
                "flood_payloads",
                payloads
            )

        return forwarded_anything

    # =========================================================
    # Run Until Stable
    # =========================================================

    @staticmethod
    def run_until_complete(
        network,
        max_rounds=100
    ):

        rounds = 0

        while True:

            changed = Flooding.process_round(
                network
            )

            rounds += 1

            if not changed:
                break

            if rounds > max_rounds:

                raise RuntimeError(
                    "Flooding exceeded max rounds."
                )

    # =========================================================
    # Access Delivered Payloads
    # =========================================================

    @staticmethod
    def get_payloads(node):

        return node.get_state(
            "flood_payloads"
        )

    # =========================================================
    # Optional Cleanup
    # =========================================================

    @staticmethod
    def clear_payloads(network):

        for node in network.nodes.values():

            node.set_state(
                "flood_payloads",
                []
            )
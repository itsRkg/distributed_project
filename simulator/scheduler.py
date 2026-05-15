# simulator/scheduler.py

class Scheduler:
    """
    Controls synchronous execution of distributed algorithms.
    """

    def __init__(self, network):

        self.network = network

    # =========================================================
    # Core Execution
    # =========================================================

    def run_round(self, verbose=False):
        """
        Execute exactly one synchronous round.
        """

        if verbose:
            print(f"\n=== ROUND {self.network.get_round()} ===")

        self.network.run_round()

        if verbose:
            self.network.print_statistics()

    # =========================================================
    # Fixed-Round Execution
    # =========================================================

    def run_rounds(self, num_rounds, verbose=False):
        """
        Execute a fixed number of rounds.
        """

        for _ in range(num_rounds):
            self.run_round(verbose=verbose)

    # =========================================================
    # Conditional Execution
    # =========================================================

    def run_until(
        self,
        condition_fn,
        max_rounds=100,
        verbose=False
    ):
        """
        Run until condition function becomes True.

        Parameters
        ----------
        condition_fn : callable
            Function taking network as input.

        max_rounds : int
            Safety bound preventing infinite loops.
        """

        while not condition_fn(self.network):

            if self.network.get_round() >= max_rounds:

                raise RuntimeError(
                    f"Scheduler exceeded max rounds ({max_rounds})"
                )

            self.run_round(verbose=verbose)

    # =========================================================
    # Idle Detection
    # =========================================================

    def network_is_idle(self):
        """
        Check whether all node outboxes/inboxes are empty.
        """

        for node in self.network.nodes.values():

            if len(node.outbox) > 0:
                return False

            if len(node.inbox) > 0:
                return False

        return True

    def run_until_idle(
        self,
        max_rounds=100,
        verbose=False
    ):
        """
        Continue execution until no pending activity exists.
        """

        rounds_without_activity = 0

        while True:

            active = False

            for node in self.network.nodes.values():

                if len(node.outbox) > 0:
                    active = True
                    break

            if not active:

                rounds_without_activity += 1

            else:

                rounds_without_activity = 0

            # Need one empty round to stabilize
            if rounds_without_activity >= 1:
                break

            if self.network.get_round() >= max_rounds:

                raise RuntimeError(
                    f"Scheduler exceeded max rounds ({max_rounds})"
                )

            self.run_round(verbose=verbose)

    # =========================================================
    # Debugging
    # =========================================================

    def print_summary(self):

        print("\n=== Scheduler Summary ===")

        print(f"Final Round: {self.network.get_round()}")
        print(
            f"Messages Sent: "
            f"{self.network.get_total_messages_sent()}"
        )
        print(
            f"Bytes Sent: "
            f"{self.network.get_total_bytes_sent()}"
        )
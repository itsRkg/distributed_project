# tests/test_metrics.py

from utils.graph_generator import GraphGenerator
from utils.metrics import Metrics


def main():

    # ==========================================
    # Create Graph
    # ==========================================

    network = GraphGenerator.path_graph(5)

    # ==========================================
    # Example Dominating Set
    # ==========================================

    dominating_set = {1, 3}

    # ==========================================
    # Compute Exact OPT
    # ==========================================

    optimal_set = (
        Metrics.brute_force_minimum_dominating_set(
            network
        )
    )

    print("\nExact Optimal Dominating Set:")
    print(sorted(optimal_set))

    # ==========================================
    # Experiment Summary
    # ==========================================

    summary = Metrics.summarize_experiment(
        network,
        dominating_set,
        optimal_set
    )

    Metrics.print_summary(summary)


if __name__ == "__main__":
    main()
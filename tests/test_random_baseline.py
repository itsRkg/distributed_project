# tests/test_random_baseline.py

from utils.graph_generator import (
    GraphGenerator
)

from utils.validators import (
    DominatingSetValidator
)

from utils.metrics import (
    Metrics
)

from algorithms.random_baseline import (
    RandomBaselineDS
)


def run_test(network, name):

    print(f"\n{'='*70}")
    print(f"Testing Random Baseline: {name}")
    print(f"{'='*70}")

    dominating_set = (
        RandomBaselineDS.run(
            network,
            c=1.0,
            seed=42,
            verbose=True
        )
    )

    # ==========================================
    # Validation
    # ==========================================

    DominatingSetValidator.print_validation_report(
        network,
        dominating_set
    )

    # ==========================================
    # Exact OPT
    # ==========================================

    optimal_set = None

    if len(network.nodes) <= 20:

        optimal_set = (
            Metrics.brute_force_minimum_dominating_set(
                network
            )
        )

        print("\nExact Optimal DS:")

        print(sorted(optimal_set))

        ratio = Metrics.approximation_ratio(
            network,
            dominating_set,
            len(optimal_set)
        )

        print(
            f"\nApproximation Ratio: "
            f"{ratio:.3f}"
        )

    # ==========================================
    # Summary
    # ==========================================

    summary = Metrics.summarize_experiment(
        network,
        dominating_set,
        optimal_set
    )

    Metrics.print_summary(summary)


def main():

    # ==========================================
    # Path Graph
    # ==========================================

    path_net = GraphGenerator.path_graph(10)

    run_test(path_net, "Path Graph")

    # ==========================================
    # Cycle Graph
    # ==========================================

    cycle_net = GraphGenerator.cycle_graph(10)

    run_test(cycle_net, "Cycle Graph")

    # ==========================================
    # Star Graph
    # ==========================================

    star_net = GraphGenerator.star_graph(8)

    run_test(star_net, "Star Graph")

    # ==========================================
    # Random Graph
    # ==========================================

    random_net = (
        GraphGenerator.erdos_renyi_graph(
            n=12,
            p=0.3,
            seed=42
        )
    )

    run_test(random_net, "Erdos-Renyi Graph")


if __name__ == "__main__":
    main()
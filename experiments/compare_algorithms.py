# experiments/compare_algorithms.py

import os
import time
import pandas as pd
import matplotlib.pyplot as plt

from utils.graph_generator import GraphGenerator
from utils.metrics import Metrics

# =========================================================
# Algorithms
# =========================================================

from algorithms.greedy_baseline import (
    GreedyDominatingSet
)

from algorithms.random_baseline import (
    RandomBaselineDS
)

from algorithms.mis_dominating_set import (
    MISDominatingSet
)

from algorithms.randomized_ds import (
    RandomizedDominatingSet
)

from algorithms.distributed_greedy_ds import (
    DistributedGreedyDS
)

# =========================================================
# Output Directories
# =========================================================

CSV_DIR = "experiments/results/csv"

PLOT_DIR = "experiments/results/plots"

os.makedirs(CSV_DIR, exist_ok=True)

os.makedirs(PLOT_DIR, exist_ok=True)

# =========================================================
# Algorithm Wrappers
# =========================================================

def run_greedy_baseline(network, seed):

    return GreedyDominatingSet.run(
        network,
        verbose=False
    )


def run_random_baseline(network, seed):

    return RandomBaselineDS.run(
        network,
        c=1.0,
        seed=seed,
        verbose=False
    )


def run_mis(network, seed):

    return MISDominatingSet.run(
        network,
        seed=seed,
        verbose=False
    )


def run_randomized_ds(network, seed):

    return RandomizedDominatingSet.run(
        network,
        c=1.0,
        seed=seed,
        verbose=False
    )


def run_distributed_greedy(network, seed):

    # seed unused intentionally
    return DistributedGreedyDS.run(
        network,
        verbose=False
    )

# =========================================================
# Registry
# =========================================================

ALGORITHMS = {
    "GreedyBaseline": run_greedy_baseline,
    "RandomBaseline": run_random_baseline,
    "MIS": run_mis,
    "RandomizedDS": run_randomized_ds,
    "DistributedGreedy": run_distributed_greedy
}

# =========================================================
# Graph Builder
# =========================================================

def build_graph(graph_type, n, seed):

    if graph_type == "path":

        return GraphGenerator.path_graph(n)

    elif graph_type == "cycle":

        return GraphGenerator.cycle_graph(n)

    elif graph_type == "erdos_renyi":

        return (
            GraphGenerator.erdos_renyi_graph(
                n=n,
                p=0.2,
                seed=seed
            )
        )

    elif graph_type == "barabasi":

        m = max(1, n // 10)

        return (
            GraphGenerator.barabasi_albert_graph(
                n=n,
                m=m,
                seed=seed
            )
        )

    elif graph_type == "watts_strogatz":

        k = min(4, n - 1)

        return (
            GraphGenerator.watts_strogatz_graph(
                n=n,
                k=k,
                p=0.2,
                seed=seed
            )
        )

    else:

        raise ValueError(
            f"Unknown graph type: {graph_type}"
        )

# =========================================================
# Single Experiment
# =========================================================

def run_single_experiment(
    graph_type,
    n,
    algorithm_name,
    trial
):

    seed = 1000 + trial

    network = build_graph(
        graph_type,
        n,
        seed
    )

    algorithm = ALGORITHMS[
        algorithm_name
    ]

    start_time = time.time()

    dominating_set = algorithm(
        network,
        seed
    )

    runtime = (
        time.time() - start_time
    )

    optimal_set = None

    if n <= 20:

        optimal_set = (
            Metrics
            .brute_force_minimum_dominating_set(
                network
            )
        )

    summary = (
        Metrics.summarize_experiment(
            network,
            dominating_set,
            optimal_set
        )
    )

    summary["graph_type"] = graph_type

    summary["algorithm"] = algorithm_name

    summary["trial"] = trial

    summary["runtime_sec"] = runtime

    return summary

# =========================================================
# Main Experiment Runner
# =========================================================

def run_experiments():

    graph_types = [
        "path",
        "cycle",
        "erdos_renyi",
        "barabasi",
        "watts_strogatz"
    ]

    node_sizes = [
        10,
        20,
        40,
        80
    ]

    trials = 5

    results = []

    total_jobs = (
        len(graph_types)
        * len(node_sizes)
        * len(ALGORITHMS)
        * trials
    )

    completed = 0

    for graph_type in graph_types:

        for n in node_sizes:

            for algorithm_name in ALGORITHMS:

                for trial in range(trials):

                    completed += 1

                    print(
                        f"[{completed}/{total_jobs}] "
                        f"{graph_type} "
                        f"n={n} "
                        f"{algorithm_name} "
                        f"trial={trial}"
                    )

                    try:

                        summary = (
                            run_single_experiment(
                                graph_type,
                                n,
                                algorithm_name,
                                trial
                            )
                        )

                        results.append(summary)

                    except Exception as e:

                        print(
                            f"FAILED: "
                            f"{algorithm_name} "
                            f"{graph_type} "
                            f"n={n}: {e}"
                        )

    df = pd.DataFrame(results)

    csv_path = (
        f"{CSV_DIR}/experiment_results.csv"
    )

    df.to_csv(csv_path, index=False)

    print(
        f"\nSaved CSV:"
    )

    print(csv_path)

    return df

# =========================================================
# Plot Generation
# =========================================================

def generate_plot(
    df,
    metric,
    graph_type
):

    subset = df[
        df["graph_type"] == graph_type
    ]

    if subset.empty:
        return

    grouped = (
        subset
        .groupby(
            ["algorithm", "num_nodes"]
        )[metric]
        .mean()
        .reset_index()
    )

    plt.figure(figsize=(10, 6))

    for algorithm in grouped[
        "algorithm"
    ].unique():

        alg_df = grouped[
            grouped["algorithm"]
            == algorithm
        ]

        plt.plot(
            alg_df["num_nodes"],
            alg_df[metric],
            marker="o",
            label=algorithm
        )

    plt.xlabel("Number of Nodes")

    plt.ylabel(metric)

    plt.title(
        f"{metric} vs n "
        f"({graph_type})"
    )

    plt.legend()

    plt.grid(True)

    output_path = (
        f"{PLOT_DIR}/"
        f"{graph_type}_{metric}.png"
    )

    plt.savefig(output_path)

    plt.close()

    print(
        f"Saved plot: "
        f"{output_path}"
    )

# =========================================================
# Generate All Plots
# =========================================================

def generate_all_plots(df):

    metrics = [
        "dominating_set_size",
        "approximation_ratio",
        "messages",
        "rounds",
        "runtime_sec"
    ]

    for graph_type in df[
        "graph_type"
    ].unique():

        for metric in metrics:

            if metric not in df.columns:
                continue

            generate_plot(
                df,
                metric,
                graph_type
            )

# =========================================================
# Main
# =========================================================

if __name__ == "__main__":

    df = run_experiments()

    generate_all_plots(df)
# Distributed Dominating Set Approximation in the CONGEST Model

This project implements and experimentally evaluates several distributed algorithms for the **Dominating Set** problem in graph networks under a CONGEST-style distributed communication model.

The project was developed as a distributed computing systems project focused on:
- distributed graph algorithms,
- message-passing systems,
- locality-constrained communication,
- dominating set approximation,
- experimental scalability analysis.

The codebase contains:
- a custom distributed simulator,
- multiple distributed dominating set algorithms,
- flooding middleware,
- distributed leader election,
- experiment pipelines,
- automated graph generation,
- scalability and communication-complexity analysis.

---

# 1. Problem Overview

Given an undirected graph:

```text
G = (V, E)
```

a **Dominating Set (DS)** is a subset of nodes:

```text
D ⊆ V
```

such that every node in the graph is either:
- inside `D`, or
- adjacent to at least one node in `D`.

The goal is to find a **small** dominating set.

The minimum dominating set problem is NP-hard. :contentReference[oaicite:0]{index=0}

Because exact solutions are computationally difficult, this project studies:
- approximation algorithms,
- distributed algorithms,
- randomized algorithms,
- communication/quality tradeoffs.

---

# 2. Distributed Computing Model

The project simulates a simplified version of the **CONGEST** distributed model.

Key assumptions:
- computation proceeds in synchronous rounds,
- nodes only communicate with neighbors,
- communication is local,
- nodes do not have global graph knowledge,
- algorithms must coordinate through message passing.

This project intentionally emphasizes:
- locality,
- distributed coordination,
- communication complexity,
- scalability.

---

# 3. Main Project Goals

The project studies the tradeoff between:

```text
solution quality  vs  communication cost
```

Different algorithms use different levels of:
- coordination,
- randomness,
- communication,
- synchronization.

The experiments compare:
- dominating set size,
- approximation ratio,
- message complexity,
- rounds,
- runtime,
- scalability across graph families.

---

# 4. Project Structure

```text
distributed_project/
│
├── simulator/
├── algorithms/
├── utils/
├── experiments/
├── tests/
│
├── README.md
└── requirements.txt
```

---

# 5. Simulator Architecture

The simulator is the foundation of the entire project.

It implements:
- synchronous distributed rounds,
- local message passing,
- neighbor-only communication,
- distributed node state,
- communication accounting.

---

# 6. Simulator Files

## simulator/message.py

Defines the `Message` object.

Each message contains:
- sender,
- receiver,
- payload,
- round metadata.

Messages are passed between neighboring nodes.

---

## simulator/node.py

Defines a distributed node.

Each node maintains:
- local state,
- inbox,
- outbox,
- neighbor list.

Nodes can:
- send messages to neighbors,
- receive messages,
- maintain distributed algorithm state.

Important property:
- nodes can ONLY communicate with neighbors.

This enforces locality correctly.

---

## simulator/network.py

Defines the distributed network.

Responsibilities:
- stores graph topology,
- stores all nodes,
- executes synchronous rounds,
- delivers queued messages,
- tracks statistics.

Tracks:
- total rounds,
- total messages,
- communication statistics.

This is the core distributed execution engine.

---

## simulator/scheduler.py

Provides helper scheduling utilities for:
- synchronous execution,
- round coordination,
- future extensibility.

---

# 7. Utility Layer

The `utils/` directory contains helper infrastructure used by all algorithms and experiments.

---

# 8. Utility Files

## utils/graph_generator.py

Generates graph topologies using NetworkX.

Supported graph families:
- Path graphs
- Cycle graphs
- Grid graphs
- Erdős–Rényi random graphs
- Barabási–Albert scale-free graphs
- Watts–Strogatz small-world graphs

These graph families are used for scalability and topology experiments.

---

## utils/validators.py

Validates dominating sets.

Checks:
- whether all nodes are dominated,
- uncovered nodes,
- domination correctness.

Used by every algorithm test.

---

## utils/metrics.py

Computes experiment statistics.

Supports:
- dominating set size,
- approximation ratio,
- communication statistics,
- runtime,
- experiment summaries.

For small graphs (`n <= 20`):
- exact optimal dominating sets are computed using brute force.

This enables approximation-ratio evaluation.

---

# 9. Algorithms Overview

The project implements multiple algorithmic paradigms.

Each algorithm represents a different distributed computing strategy.

---

# 10. Algorithm Categories

| Algorithm | Type |
|---|---|
| GreedyBaseline | centralized approximation |
| RandomBaseline | local randomized |
| MISDominatingSet | distributed symmetry breaking |
| RandomizedDominatingSet | iterative local approximation |
| DistributedGreedyDS | coordinated distributed optimization |

This creates a strong comparative framework.

---

# 11. Algorithm Files

---

# algorithms/flooding.py

Implements reusable distributed flooding middleware.

Purpose:
- propagate information through the network,
- multi-hop communication,
- duplicate suppression.

Features:
- neighbor-only forwarding,
- synchronous flooding,
- duplicate flood detection,
- reusable broadcast primitive.

This file became essential for:
- distributed greedy coordination,
- leader election,
- multi-hop information propagation.

---

# algorithms/leader_election.py

Implements distributed leader election.

Strategy:
- minimum node ID flooding,
- repeated local propagation,
- convergence to a global leader.

Used primarily by:
- `DistributedGreedyDS`.

Properties:
- fully distributed,
- locality-correct,
- synchronous.

---

# algorithms/greedy_baseline.py

Implements a centralized greedy dominating set heuristic.

This is NOT fully distributed.

Purpose:
- provide a strong approximation-quality baseline,
- compare centralized vs distributed quality.

Strategy:
- repeatedly select node covering most uncovered vertices.

Expected behavior:
- high solution quality,
- low approximation ratio,
- unrealistic centralized assumptions.

---

# algorithms/random_baseline.py

Implements a simple decentralized randomized algorithm.

Strategy:
- nodes independently join DS with degree-aware probability,
- local domination propagation,
- repair uncovered nodes.

Properties:
- minimal coordination,
- very low communication,
- fully decentralized.

Expected behavior:
- low communication cost,
- weaker dominating sets.

This acts as the simplest distributed baseline.

---

# algorithms/mis_dominating_set.py

Implements a distributed MIS-based dominating set algorithm.

Important graph-theoretic fact:

```text
Every maximal independent set is also a dominating set.
```

A maximal independent set (MIS) is one of the most fundamental distributed graph primitives. :contentReference[oaicite:1]{index=1}

Strategy:
- nodes generate random priorities,
- neighbors exchange priorities,
- local maxima join MIS,
- selected nodes and neighbors deactivate.

Properties:
- distributed symmetry breaking,
- locality-based coordination,
- no global communication.

This algorithm is theoretically important because MIS is one of the most fundamental primitives in distributed graph algorithms. :contentReference[oaicite:2]{index=2}

---

# algorithms/randomized_ds.py

Implements an iterative distributed randomized dominating set approximation.

Strategy:
- probabilistic candidate selection,
- local candidate conflict resolution,
- iterative domination,
- local coordination.

Unlike MIS:
- nearby dominators may coexist,
- stricter independence is not enforced.

Expected behavior:
- better DS quality than pure random baseline,
- lower communication than globally coordinated greedy.

This acts as a middle-ground distributed approximation algorithm.

---

# algorithms/distributed_greedy_ds.py

Implements the main coordinated distributed greedy algorithm.

This is the most communication-heavy algorithm in the project.

Strategy:
1. leader election,
2. flooding-based coverage reporting,
3. leader chooses best node,
4. flooding-based selection propagation,
5. repeat until fully dominated.

Important property:
- all communication remains locality-correct.

No illegal global communication is used.

This algorithm experimentally studies:
- distributed coordination overhead,
- communication vs approximation tradeoffs.

Expected behavior:
- best distributed solution quality,
- highest communication cost.

---

# 12. Experiments

The `experiments/` directory contains the experiment framework.

---

# experiments/compare_algorithms.py

Main experiment runner.

Responsibilities:
- generate graphs,
- run all algorithms,
- collect statistics,
- average multiple trials,
- save CSV results,
- generate plots.

The framework evaluates:
- scalability,
- communication complexity,
- approximation quality,
- topology sensitivity.

---

# 13. Generated Outputs

Experiment outputs are stored in:

```text
experiments/results/
```

---

# CSV Results

```text
experiments/results/csv/
```

Contains:
- raw experiment data,
- algorithm statistics,
- graph metadata.

---

# Plots

```text
experiments/results/plots/
```

Automatically generated plots include:
- DS size vs number of nodes,
- approximation ratio vs graph size,
- messages vs graph size,
- rounds vs graph size,
- runtime vs graph size.

---

# 14. Tests

The `tests/` directory contains independent validation scripts for every major component.

Examples:
- flooding tests,
- leader election tests,
- dominating set validation,
- algorithm correctness tests.

Each algorithm can be run independently.

---

# 15. Experimental Methodology

Experiments are designed carefully to avoid misleading conclusions.

Features:
- multiple graph families,
- multiple graph sizes,
- repeated randomized trials,
- averaged metrics.

This is important because randomized distributed algorithms may exhibit high variance.

---

# 16. Graph Families Studied

The project studies several graph families because distributed algorithms behave differently depending on topology.

Studied families:
- Paths
- Cycles
- Erdős–Rényi random graphs
- Barabási–Albert scale-free graphs
- Watts–Strogatz small-world graphs

This allows topology-sensitive evaluation.

---

# 17. Main Experimental Questions

The project experimentally studies:

---

## A. Communication vs Solution Quality

Do better dominating sets require more communication?

Expected:
- coordinated algorithms produce smaller DS,
- decentralized algorithms communicate less.

---

## B. Effect of Graph Topology

How do graph structures affect:
- domination quality,
- communication overhead,
- scalability?

---

## C. Distributed Coordination Cost

How expensive are:
- flooding,
- leader coordination,
- synchronization?

---

## D. Scalability

How do algorithms behave as:

```text
n → large
```

---

# 18. Main Contributions of the Project

The project contributes:
- a reusable distributed graph simulator,
- locality-correct message passing,
- flooding middleware,
- multiple distributed DS paradigms,
- comparative distributed experiments,
- communication-complexity analysis,
- scalability studies.

---

# 19. Setup Instructions

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# 20. Running Tests

Example:

```bash
python -m tests.test_random_baseline

python -m tests.test_mis_dominating_set

python -m tests.test_randomized_ds

python -m tests.test_distributed_greedy_ds
```

---

# 21. Running Experiments

Run the full experiment suite:

```bash
python -m experiments.compare_algorithms
```

Outputs:
- CSV files,
- plots,
- experiment summaries.

---

# 22. Important Notes

This project prioritizes:
- practical distributed implementation,
- locality correctness,
- communication-aware design,
- experimental analysis.

The implementations are inspired by distributed graph algorithm literature but intentionally simplified for:
- experimentation,
- visualization,
- systems understanding.

The project is therefore:
- educational,
- experimental,
- systems-oriented,
rather than a fully theorem-optimal implementation of the original papers.

---

# 23. References

Distributed Dominating Set Approximation in the CONGEST Model:  
:contentReference[oaicite:3]{index=3}

Distributed Symmetry Breaking and Ruling Sets:  
:contentReference[oaicite:4]{index=4}

Distributed Approximation of Maximum Independent Set and Maximum Matching:  
:contentReference[oaicite:5]{index=5}

Distributed MIS in O(log log n) Awake Complexity:  
:contentReference[oaicite:6]{index=6}
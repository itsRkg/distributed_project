# tests/test_graph_generator.py

from utils.graph_generator import GraphGenerator


def print_network_info(network, name):

    print(f"\n=== {name} ===")

    print(network)

    for node_id, node in network.nodes.items():

        print(
            f"Node {node_id}: "
            f"neighbors = {sorted(node.neighbors)}"
        )


def main():

    # ==========================================
    # Path Graph
    # ==========================================

    path_net = GraphGenerator.path_graph(5)

    print_network_info(path_net, "Path Graph")

    # ==========================================
    # Cycle Graph
    # ==========================================

    cycle_net = GraphGenerator.cycle_graph(5)

    print_network_info(cycle_net, "Cycle Graph")

    # ==========================================
    # Grid Graph
    # ==========================================

    grid_net = GraphGenerator.grid_graph(2, 3)

    print_network_info(grid_net, "Grid Graph")

    # ==========================================
    # Random Graph
    # ==========================================

    random_net = GraphGenerator.erdos_renyi_graph(
        n=6,
        p=0.4,
        seed=42
    )

    print_network_info(random_net, "Erdos-Renyi Graph")


if __name__ == "__main__":
    main()
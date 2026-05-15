# tests/test_validators.py

from utils.graph_generator import GraphGenerator
from utils.validators import DominatingSetValidator


def main():

    # ==========================================
    # Create Test Graph
    # ==========================================

    network = GraphGenerator.path_graph(5)

    # Path:
    # 0 -- 1 -- 2 -- 3 -- 4

    # ==========================================
    # Valid Dominating Set
    # ==========================================

    dominating_set = {1, 3}

    print("\nTesting VALID dominating set")

    DominatingSetValidator.print_validation_report(
        network,
        dominating_set
    )

    # ==========================================
    # Invalid Dominating Set
    # ==========================================

    bad_set = {0}

    print("\nTesting INVALID dominating set")

    DominatingSetValidator.print_validation_report(
        network,
        bad_set
    )

    # ==========================================
    # Node-Level Queries
    # ==========================================

    print("\n=== Node Coverage Checks ===")

    for node_id in range(5):

        covered = (
            DominatingSetValidator.is_node_covered(
                network,
                dominating_set,
                node_id
            )
        )

        dominators = (
            DominatingSetValidator.dominating_neighbors(
                network,
                dominating_set,
                node_id
            )
        )

        print(
            f"Node {node_id}: "
            f"covered={covered}, "
            f"dominators={dominators}"
        )


if __name__ == "__main__":
    main()
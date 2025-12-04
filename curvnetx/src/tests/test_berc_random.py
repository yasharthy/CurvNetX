# test_berc_random.py

import sys
from pathlib import Path

# project_root / src
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import networkx as nx
from curvnetx import CurvatureCalculator


def test_int_labeled_graph():
    print("\n=== BERC Test 1: integer-labeled random graph with annotation ===")

    # 1) Build graph
    G = nx.gnm_random_graph(n=20, m=40, seed=0)

    # 2) Calculator
    calc = CurvatureCalculator(G, copy=False)

    # 3) Compute + annotate (BERC is node-only)
    res = calc.annotate(
        "berc",            # method name registered in curvnetx.methods.berc
        prefix="berc",     # node attribute: berc_node
        script_path=None,  # auto-detect .wl in backends/
        workdir=None,      # or "berc_debug_int" to keep temp files
    )

    node_curv = res.node
    edge_curv = res.edge  # should be None for BERC

    print(f"Nodes: {len(G.nodes())}, Edges: {len(G.edges())}")
    print(f"Node curvature dict size: {len(node_curv)}")
    print(f"Edge curvature dict is None? {edge_curv is None}")

    print("\nSample entries from node_curv (int labels):")
    for i, (node, k) in enumerate(node_curv.items()):
        print(f"  {node!r} -> {k} (type(node)={type(node)})")
        if i >= 4:
            break

    print("\nSample annotated nodes (G.nodes(data=True)):")  # should have 'berc_node'
    for i, (n, data) in enumerate(G.nodes(data=True)):
        print(f"  {n!r}: {data}")
        if i >= 4:
            break


def test_string_labeled_graph():
    print("\n=== BERC Test 2: STRING-labeled random graph with annotation ===")

    # 1) Base int graph
    G_int = nx.gnm_random_graph(n=20, m=40, seed=0)

    # 2) Relabel nodes → strings: 0 -> "v0", ...
    mapping = {i: f"v{i}" for i in G_int.nodes()}
    G_str = nx.relabel_nodes(G_int, mapping)

    print("Example node labels:", list(G_str.nodes())[:5])

    # 3) Calculator
    calc = CurvatureCalculator(G_str, copy=False)

    # 4) Compute + annotate
    res = calc.annotate(
        "berc",
        prefix="berc",      # node attribute: berc_node
        script_path=None,
        workdir=None,       # or "berc_debug_str" to keep temp files
    )

    node_curv = res.node
    edge_curv = res.edge  # should be None

    print(f"Nodes: {len(G_str.nodes())}, Edges: {len(G_str.edges())}")
    print(f"Node curvature dict size: {len(node_curv)}")
    print(f"Edge curvature dict is None? {edge_curv is None}")

    print("\nSample entries from node_curv (string labels):")
    for i, (node, k) in enumerate(node_curv.items()):
        print(f"  {node!r} -> {k} (type(node)={type(node)})")
        if i >= 4:
            break

    print("\nSample annotated nodes (G_str.nodes(data=True)):")  # should have 'berc_node'
    for i, (n, data) in enumerate(G_str.nodes(data=True)):
        print(f"  {n!r}: {data}")
        if i >= 4:
            break


def main():
    test_int_labeled_graph()
    test_string_labeled_graph()


if __name__ == "__main__":
    main()

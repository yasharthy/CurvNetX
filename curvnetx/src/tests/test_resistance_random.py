# test_resistance_random.py

import sys
from pathlib import Path

# project_root / src
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import networkx as nx
from curvnetx import CurvatureCalculator


def test_int_labeled_graph():
    print("\n=== Resistance Test 1: integer-labeled random graph with annotation ===")

    # 1) Build a connected random graph
    G = nx.gnm_random_graph(n=20, m=40, seed=0)
    # Ensure connected (gnm_random_graph usually is, but just in case)
    if not nx.is_connected(G):
        G = max(nx.connected_components(G), key=len)
        G = G.subgraph(G).copy()

    # 2) Calculator
    calc = CurvatureCalculator(G, copy=False)

    # 3) Compute + annotate
    res = calc.annotate(
        "resistance",   # method name
        prefix="rc",    # attributes: rc_node, rc_edge
        weight="weight" # or any other edge weight attr; for unweighted graphs it's fine
    )

    node_curv = res.node
    edge_curv = res.edge

    print(f"Nodes: {len(G.nodes())}, Edges: {len(G.edges())}")
    print(f"Node curvature dict size: {len(node_curv)}")
    print(f"Edge curvature dict size: {len(edge_curv)}")

    print("\nSample entries from node_curv (int labels):")
    for i, (node, k) in enumerate(node_curv.items()):
        print(f"  {node!r} -> {k} (type(node)={type(node)})")
        if i >= 4:
            break

    print("\nSample entries from edge_curv (int labels):")
    for i, (edge, k) in enumerate(edge_curv.items()):
        u, v = edge
        print(f"  {edge} -> {k} (types=({type(u)}, {type(v)}))")
        if i >= 4:
            break

    print("\nSample annotated nodes (G.nodes(data=True)):")  # should have 'rc_node'
    for i, (n, data) in enumerate(G.nodes(data=True)):
        print(f"  {n!r}: {data}")
        if i >= 4:
            break

    print("\nSample annotated edges (G.edges(data=True)):")  # should have 'rc_edge'
    for i, (u, v, data) in enumerate(G.edges(data=True)):
        print(f"  ({u!r}, {v!r}): {data}")
        if i >= 4:
            break


def test_string_labeled_graph():
    print("\n=== Resistance Test 2: STRING-labeled random graph with annotation ===")

    # 1) Base int graph
    G_int = nx.gnm_random_graph(n=20, m=40, seed=0)
    if not nx.is_connected(G_int):
        G_int = G_int.subgraph(max(nx.connected_components(G_int), key=len)).copy()

    # 2) Relabel nodes → strings: 0 -> "v0", ...
    mapping = {i: f"v{i}" for i in G_int.nodes()}
    G_str = nx.relabel_nodes(G_int, mapping)

    print("Example node labels:", list(G_str.nodes())[:5])

    # 3) Calculator
    calc = CurvatureCalculator(G_str, copy=False)

    # 4) Compute + annotate
    res = calc.annotate(
        "resistance",
        prefix="rc",        # attributes: rc_node, rc_edge
        weight="weight",
    )

    node_curv = res.node
    edge_curv = res.edge

    print(f"Nodes: {len(G_str.nodes())}, Edges: {len(G_str.edges())}")
    print(f"Node curvature dict size: {len(node_curv)}")
    print(f"Edge curvature dict size: {len(edge_curv)}")

    print("\nSample entries from node_curv (string labels):")
    for i, (node, k) in enumerate(node_curv.items()):
        print(f"  {node!r} -> {k} (type(node)={type(node)})")
        if i >= 4:
            break

    print("\nSample entries from edge_curv (string labels):")
    for i, (edge, k) in enumerate(edge_curv.items()):
        u, v = edge
        print(f"  {edge} -> {k} (types=({type(u)}, {type(v)}))")
        if i >= 4:
            break

    print("\nSample annotated nodes (G_str.nodes(data=True)):")  # should have 'rc_node'
    for i, (n, data) in enumerate(G_str.nodes(data=True)):
        print(f"  {n!r}: {data}")
        if i >= 4:
            break

    print("\nSample annotated edges (G_str.edges(data=True)):")  # should have 'rc_edge'
    for i, (u, v, data) in enumerate(G_str.edges(data=True)):
        print(f"  ({u!r}, {v!r}): {data}")
        if i >= 4:
            break


def main():
    test_int_labeled_graph()
    test_string_labeled_graph()


if __name__ == "__main__":
    main()

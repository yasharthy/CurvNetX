"""Run both seeded examples and save the graphs and curvatures as CSV."""

import csv
import json
import random
from importlib.metadata import version
from pathlib import Path
from platform import python_version

import networkx as nx

from curvnetx import CurvatureCalculator


OUTPUT = Path(__file__).resolve().parent / "outputs"


def run_example(name, graph):
    calc = CurvatureCalculator(graph)
    results = {
        "berc": calc.compute("berc"),
        "forman": calc.compute("forman"),
        "haantjes": calc.compute("haantjes"),
        "menger": calc.compute("menger"),
        "ollivier": calc.compute("ollivier"),
        "resistance": calc.compute("resistance", weight=None),
        "sectional": calc.compute("sectional"),
    }
    weighted = nx.is_weighted(graph)
    if weighted:
        # Interpret the same numbers as lengths and conductances in separate runs.
        results["ollivier_length"] = calc.compute("ollivier", use_edge_weights=True)
        results["resistance_conductance"] = calc.compute("resistance", weight="weight")

    with (OUTPUT / f"{name}_nodes.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["node", *results])
        for node in graph:
            writer.writerow([node, *(r.node[node] for r in results.values())])

    # The first columns are the input edge list. BERC only has node values.
    edges = {key: result.edge for key, result in results.items() if result.edge is not None}
    with (OUTPUT / f"{name}_edges.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        fields = ["u", "v", "weight"] if weighted else ["u", "v"]
        writer.writerow([*fields, *edges])
        for u, v, data in graph.edges(data=True):
            row = [u, v, data["weight"]] if weighted else [u, v]
            writer.writerow([*row, *(values[u, v] for values in edges.values())])

    print(f"{name}: {len(graph)} nodes, {graph.number_of_edges()} edges")


def main():
    OUTPUT.mkdir(exist_ok=True)
    graph = nx.gnm_random_graph(n=20, m=40, seed=0)
    run_example("gnm", graph)

    hubs = nx.barabasi_albert_graph(n=10, m=2, seed=1)
    rng = random.Random(2)
    for u, v in sorted(hubs.edges()):
        hubs.edges[u, v]["weight"] = rng.randint(1, 4)
    hubs = nx.relabel_nodes(hubs, {i: f"v{i}" for i in hubs})
    run_example("weighted", hubs)

    packages = ["curvnetx", "networkx", "numpy", "scipy", "cvxpy", "ecos", "igraph", "torch"]
    versions = {"python": python_version(), **{name: version(name) for name in packages}}
    (OUTPUT / "versions.json").write_text(json.dumps(versions, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

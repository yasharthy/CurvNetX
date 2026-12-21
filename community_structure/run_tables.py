"""Curvature calculations for community structure experiments."""

import argparse
import csv
import json
import math
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from platform import python_version

import networkx as nx
import numpy as np

from curvnetx import CurvatureCalculator
from curvnetx.backends.mh_backend import compute_menger_haantjes


def annotate_resistance(G: nx.Graph) -> nx.Graph:
    """Return a copy with unweighted resistance curvature on every edge.

    Compute within each connected component, then use all edges together
    for the graph's curvature gap. Preserve any original edge weights.
    """
    result = G.copy()
    for nodes in nx.connected_components(G):
        calc = CurvatureCalculator(G.subgraph(nodes), copy=False)
        values = calc.edge_curvature("resistance", weight=None)
        nx.set_edge_attributes(result, values, "curv_resistance_edge")
    return result


METHODS = ("forman", "ollivier", "sectional", "menger", "haantjes", "resistance")
OUTPUT = Path(__file__).resolve().parent / "outputs"
PREVIEW = {"sbm_0", "lfr_40_0.05", "karate", "football"}


def sectional_edges(graph):
    """Exact unweighted edge averages without enumerating unrelated triples."""
    values = {}
    for component in nx.connected_components(graph):
        subgraph = graph.subgraph(component)
        distances = dict(nx.all_pairs_shortest_path_length(subgraph))
        for u, v in subgraph.edges:
            # d(u,v) = 1. Unequal distances to the third node give rho=1
            # (geodesic). Equal distances give rho=2. Neither endpoint ties.
            ties = sum(distances[u][w] == distances[v][w] for w in component)
            count = len(component) - 2
            values[u, v] = 1 + ties / count if count else math.nan
    return values


def annotate_edges(graph):
    result = annotate_resistance(graph)
    calc = CurvatureCalculator(result, copy=False)
    calc.annotate("forman")
    calc.annotate("ollivier", use_edge_weights=False)
    # The shared backend already computes both path sums in one pass.
    menger, haantjes, _, _ = compute_menger_haantjes(graph)
    nx.set_edge_attributes(result, menger, "curv_menger_edge")
    nx.set_edge_attributes(result, haantjes, "curv_haantjes_edge")
    nx.set_edge_attributes(result, sectional_edges(graph), "curv_sectional_edge")
    return result


def curvature_gap(within, between):
    """Absolute mean difference divided by the RMS of two sample SDs."""
    if min(len(within), len(between)) < 2:
        return math.nan
    scale = np.sqrt((np.var(within, ddof=1) + np.var(between, ddof=1)) / 2)
    return abs(np.mean(within) - np.mean(between)) / scale if scale else math.nan


def statistics(graph, label):
    groups = nx.get_node_attributes(graph, label)
    sizes = list(Counter(groups.values()).values())
    within = sum(groups[u] == groups[v] for u, v in graph.edges)
    between = graph.size() - within
    possible = sum(math.comb(n, 2) for n in sizes)
    p_within = within / possible
    p_between = between / (math.comb(len(graph), 2) - possible)
    return dict(nodes=len(graph), edges=graph.size(), groups=len(sizes),
                min_size=min(sizes), mean_size=len(graph) / len(sizes), max_size=max(sizes),
                components=nx.number_connected_components(graph),
                mean_degree=2 * graph.size() / len(graph), max_degree=max(dict(graph.degree).values()),
                within=within, between=between, density_ratio=p_within / p_between)


def graph_digest(graph, label):
    """Hash ordered node labels, communities, edges and original weights."""
    nodes = [(n, graph.nodes[n][label]) for n in graph]
    edges = list(graph.edges(data="weight", default=1))
    return sha256(json.dumps([nodes, edges], separators=(",", ":")).encode()).hexdigest()


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def calculate(graph, label, football_path=None):
    annotated = annotate_edges(graph)
    edges = []
    for u, v in graph.edges:
        values = {m: annotated.edges[u, v][f"curv_{m}_edge"] for m in METHODS}
        if not all(map(math.isfinite, values.values())):
            raise ValueError(f"Invalid curvature on edge {(u, v)}")
        edges.append(dict(u=u, v=v, within=graph.nodes[u][label] == graph.nodes[v][label], **values))
    if football_path:
        write_csv(football_path, edges)
    # Pool all components before partitioning the observations.
    return {m: curvature_gap([e[m] for e in edges if e["within"]],
                             [e[m] for e in edges if not e["within"]]) for m in METHODS}


def main():
    from networks import CHECKSUMS, networks, prepare_data

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Run four cases in outputs/preview/")
    args = parser.parse_args()
    out = OUTPUT / "preview" if args.preview else OUTPUT
    out.mkdir(parents=True, exist_ok=True)
    prepare_data()
    cases = list(networks())
    packages = ("curvnetx", "networkx", "numpy", "scipy", "torch", "igraph", "cvxpy", "ecos", "matplotlib")
    settings = {
        "mode": "preview" if args.preview else "full",
        "python": python_version(),
        "versions": {p: version(p) for p in packages},
        "input_sha256": CHECKSUMS,
        "methods": METHODS,
        "edge_weights": "unit",
        "ollivier_idleness": 0.5,
        "haantjes_cutoff": 4,
        "menger_per_triangle": math.sqrt(3),
        "gap_ddof": 1,
        "cases": {},
    }
    stats = []
    for table, name, graph, label, params in cases:
        stats.append(dict(table=table, network=name, **statistics(graph, label)))
        settings["cases"][name] = dict(table=table, label=label, parameters=params,
                                       graph_sha256=graph_digest(graph, label),
                                       selected=not args.preview or name in PREVIEW)
    write_csv(out / "network_stats.csv", stats)
    (out / "settings.json").write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")

    tables = {4: [], 5: [], 6: []}
    for table, name, graph, label, params in cases:
        if not settings["cases"][name]["selected"]:
            continue
        print(f"Table {table} / {name}", flush=True)
        path = out / "football_edges.csv" if name == "football" else None
        gaps = calculate(graph, label, path)
        tables[table].append(dict(network=name, **params, **gaps))
        write_csv(out / f"table{table}.csv", tables[table])
        print("  " + "  ".join(f"{m}={k:.6f}" for m, k in gaps.items()), flush=True)


if __name__ == "__main__":
    main()

# src/curvnetx/backends/sectional_backend.py

from typing import Any, Dict, Tuple

import itertools as it

import networkx as nx
import torch

from . import sectional_curvature as scl


Node = Any
Edge = Tuple[Any, Any]


class SectionalBackendError(RuntimeError):
    """Errors raised by the sectional curvature backend."""
    pass


def compute_sectional(
    G: nx.Graph,
) -> Tuple[Dict[Node, float], Dict[Edge, float]]:
    """
    Compute sectional curvature (SC) for a graph and return average curvature
    for nodes and edges.

    This is a library-ified version of your original compute_sc_and_attach(),
    but:

      - it does NOT modify the graph
      - it correctly maps triple indices back to the original node labels

    Parameters
    ----------
    G : networkx.Graph
        Undirected graph (treated as unweighted).

    Returns
    -------
    node_sc : Dict[node, float]
        Average sectional curvature over all triples containing the node.
    edge_sc : Dict[(u, v), float]
        Average sectional curvature over all triples containing the edge.
    """
    # 1. Shortest-path length matrix and node index mapping
    spl_matrix, node_index = scl.create_spl_matrix(G)
    num_nodes = len(node_index)

    # Invert mapping: idx -> node
    idx_to_node: Dict[int, Node] = {idx: node for node, idx in node_index.items()}

    # 2. Generate all 3-node combinations (triples) as indices
    node_combinations = torch.tensor(
        list(it.combinations(range(num_nodes), r=3)),
        device=spl_matrix.device,
        dtype=torch.long,
    )

    if node_combinations.numel() == 0:
        # Too few nodes, return NaNs
        node_sc = {n: float("nan") for n in G.nodes()}
        edge_sc = {(u, v): float("nan") for u, v in G.edges()}
        return node_sc, edge_sc

    # 3. Compute sectional curvature (rho-values) for all triples
    # sec_curv_for_graph_torch expects shape (num_graphs, n, n),
    # so we unsqueeze(0) here.
    sc_list = scl.sec_curv_for_graph_torch(spl_matrix.unsqueeze(0), node_index)
    # sc_list: shape (1, num_triples)
    sc_list = sc_list.squeeze(0)  # -> (num_triples,)

    if sc_list.shape[0] != node_combinations.shape[0]:
        raise SectionalBackendError(
            f"Mismatch between number of triples ({node_combinations.shape[0]}) "
            f"and curvature values ({sc_list.shape[0]})."
        )

    # 4. Accumulate node & edge sums / counts
    node_sums: Dict[Node, float] = {n: 0.0 for n in G.nodes()}
    node_counts: Dict[Node, int] = {n: 0 for n in G.nodes()}

    # Use sorted edge keys to be consistent
    edge_sums: Dict[Edge, float] = {tuple(sorted((u, v))): 0.0 for u, v in G.edges()}
    edge_counts: Dict[Edge, int] = {tuple(sorted((u, v))): 0 for u, v in G.edges()}

    valid_mask = ~torch.isnan(sc_list)

    num_triples = node_combinations.size(0)
    for i in range(num_triples):
        if not bool(valid_mask[i]):
            continue

        triple_idx = node_combinations[i].tolist()  # e.g. [i, j, k]
        curvature = float(sc_list[i].item())

        # Map indices back to original nodes
        n1, n2, n3 = [idx_to_node[idx] for idx in triple_idx]

        # Node contributions
        for n in (n1, n2, n3):
            node_sums[n] += curvature
            node_counts[n] += 1

        # Edge contributions: all pairs in the triple
        for u, v in ((n1, n2), (n1, n3), (n2, n3)):
            edge = tuple(sorted((u, v)))
            if edge in edge_sums:
                edge_sums[edge] += curvature
                edge_counts[edge] += 1

    # 5. Build node and edge curvature dicts (averages)
    node_sc: Dict[Node, float] = {}
    for n in G.nodes():
        if node_counts[n] > 0:
            node_sc[n] = node_sums[n] / node_counts[n]
        else:
            node_sc[n] = float("nan")

    edge_sc: Dict[Edge, float] = {}
    for u, v in G.edges():
        edge = tuple(sorted((u, v)))
        if edge_counts[edge] > 0:
            edge_sc[(u, v)] = edge_sums[edge] / edge_counts[edge]
        else:
            edge_sc[(u, v)] = float("nan")

    return node_sc, edge_sc

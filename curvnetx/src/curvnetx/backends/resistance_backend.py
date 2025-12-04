# src/curvnetx/backends/resistance_backend.py

from typing import Any, Dict, Tuple

import networkx as nx
import numpy as np
from scipy.linalg import pinv

Node = Any
Edge = Tuple[Any, Any]


class ResistanceBackendError(RuntimeError):
    """Errors raised by the resistance curvature backend."""
    pass


def resistance_matrix(G: nx.Graph, weight: str = "weight") -> Tuple[np.ndarray, list]:
    """
    Compute the resistance matrix of an undirected, connected graph and
    return it together with the node ordering used.

    Parameters
    ----------
    G : networkx.Graph
        Undirected, connected graph with non-negative edge weights.
    weight : str, default "weight"
        Edge attribute to use as weight. If edges have no such attribute,
        they are treated as unweighted (weight = 1).

    Returns
    -------
    R : np.ndarray, shape (n, n)
        Matrix where R[i, j] is the effective resistance between nodes i and j.
    nodes : list
        List of nodes corresponding to the ordering used in R.
    """
    if not nx.is_connected(G):
        raise ResistanceBackendError("The graph must be connected.")

    nodes = list(G.nodes())

    # Laplacian matrix
    L = nx.laplacian_matrix(G, nodelist=nodes, weight=weight).astype(float).toarray()

    # Moore–Penrose pseudoinverse of Laplacian
    L_pinv = pinv(L)

    n = L.shape[0]
    R = np.zeros((n, n), dtype=float)

    for i in range(n):
        for j in range(n):
            R[i, j] = L_pinv[i, i] + L_pinv[j, j] - 2.0 * L_pinv[i, j]

    return R, nodes


def compute_resistance_curvature(
    G: nx.Graph,
    *,
    weight: str = "weight",
) -> Tuple[Dict[Node, float], Dict[Edge, float]]:
    """
    Compute resistance curvature for nodes and edges in the graph G.

    This is the library version of your original compute_rc_and_attach(),
    but:
      - does NOT modify the graph
      - returns node/edge curvature dicts

    Parameters
    ----------
    G : networkx.Graph
        Undirected, connected graph.
    weight : str, default "weight"
        Edge weight attribute to use in Laplacian and adjacency.

    Returns
    -------
    node_curv : Dict[node, float]
        Resistance curvature at nodes.
    edge_curv : Dict[(u, v), float]
        Resistance curvature at edges.
    """
    # Effective resistance matrix and node order
    R, nodes = resistance_matrix(G, weight=weight)
    idx_map = {node: i for i, node in enumerate(nodes)}

    # Weighted adjacency matrix W (using same ordering)
    W = nx.to_numpy_array(G, nodelist=nodes, weight=weight)

    # Node curvature: p = 1 - 0.5 * sum_j W_ij * R_ij
    p_vec = 1.0 - 0.5 * np.sum(W * R, axis=1)

    # Build node curvature dict
    node_curv: Dict[Node, float] = {
        node: float(p_vec[i]) for i, node in enumerate(nodes)
    }

    # Edge curvature: 2 (p_u + p_v) / r_ij
    edge_curv: Dict[Edge, float] = {}
    for u, v in G.edges():
        i = idx_map[u]
        j = idx_map[v]
        p_u = node_curv[u]
        p_v = node_curv[v]
        r_ij = R[i, j]
        # Guard against zero resistance (should not happen in a connected graph with positive weights)
        # if r_ij == 0:
        #     print(f"zero division for edge ({u},{v})")
        edge_curv[(u, v)] = float(2.0 * (p_u + p_v) / r_ij)

    return node_curv, edge_curv
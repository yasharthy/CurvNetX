"""Bakry-Emery curvature K_infinity for the unnormalized graph Laplacian.

Independent implementation of the local eigenvalue formulation in
Cushing et al., https://arxiv.org/abs/2102.08687, section 2.
"""

import networkx as nx
import numpy as np


def compute_berc(G: nx.Graph) -> dict:
    """Return the curvature at each vertex, ignoring edge weights."""
    curvature = {}
    for x in G:
        neighbors = list(G[x])
        degree = len(neighbors)
        if degree == 0:
            curvature[x] = 0.0
            continue

        # Set f(x) = 0. On the neighbors, 2 Gamma(f)(x) = f.T @ f.
        # Expand 4 Gamma_2(f)(x) in terms of one- and two-step walks.
        adjacent = nx.to_numpy_array(G, nodelist=neighbors, weight=None)
        degrees = np.array([G.degree[y] for y in neighbors])
        matrix = 2.0 - 4.0 * adjacent
        matrix += np.diag(3 * degrees - degree + adjacent.sum(axis=1))

        # For each distance-two vertex z the minimizing f(z) equals twice
        # the mean over its neighbors in the first sphere (Schur complement).
        second = dict.fromkeys(z for y in neighbors for z in G[y] if z != x and z not in G[x])
        if second:
            incidence = np.array([[z in G[y] for z in second] for y in neighbors], dtype=float)
            matrix -= 4.0 * (incidence / incidence.sum(axis=0)) @ incidence.T

        curvature[x] = float(np.linalg.eigvalsh(matrix)[0] / 2)
    return curvature

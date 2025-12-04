# src/curvnetx/methods/resistance.py

from typing import Optional

import networkx as nx

from ..base import CurvatureMethod, CurvatureResult
from ..registry import register_method
from ..backends import resistance_backend


@register_method
class ResistanceMethod(CurvatureMethod):
    """
    Resistance curvature method (RC).

    Node and edge curvature derived from effective resistance.
    """

    name = "resistance"
    supports_nodes = True
    supports_edges = True

    def compute(
        self,
        G: nx.Graph,
        *,
        what: str = "both",
        weight: str = "weight",
        workdir: Optional[str] = None,  # unused, kept for API consistency
    ) -> CurvatureResult:
        """
        Compute resistance curvature on a NetworkX graph.

        Parameters
        ----------
        G : networkx.Graph
            Undirected, connected graph.
        what : {"node", "edge", "both"}, default "both"
            Which curvatures to return.
        weight : str, default "weight"
            Edge attribute to use as weights. If missing, graph is
            treated as unweighted (weight = 1 for each edge).

        Returns
        -------
        CurvatureResult
        """
        node_curv, edge_curv = resistance_backend.compute_resistance_curvature(
            G,
            weight=weight,
        )

        if what == "node":
            return CurvatureResult(node=node_curv, edge=None)
        elif what == "edge":
            return CurvatureResult(node=None, edge=edge_curv)
        elif what == "both":
            return CurvatureResult(node=node_curv, edge=edge_curv)
        else:
            raise ValueError("Parameter 'what' must be 'node', 'edge', or 'both'")

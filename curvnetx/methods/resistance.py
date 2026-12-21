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
        weight: str | None = "weight",
        workdir: Optional[str] = None,
    ) -> CurvatureResult:
        """
        Compute resistance curvature on a NetworkX graph.

        Parameters
        ----------
        G : networkx.Graph
            Undirected, connected graph.
        what : {"node", "edge", "both"}, default "both"
            Which curvatures to return.
        weight : str or None, default "weight"
            Pass None to ignore weights.
            Edge attribute giving conductance. Missing entries count as one.

        Returns
        -------
        CurvatureResult
        """
        if workdir is not None:
            raise ValueError("Resistance curvature runs in memory and does not use workdir.")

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

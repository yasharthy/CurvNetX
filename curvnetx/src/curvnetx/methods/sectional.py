# src/curvnetx/methods/sectional.py

from typing import Optional

import networkx as nx

from ..base import CurvatureMethod, CurvatureResult
from ..registry import register_method
from ..backends import sectional_backend


@register_method
class SectionalMethod(CurvatureMethod):
    """
    Sectional curvature method.

    Pure Python backend (no external executables), built on top of the
    sectional_curvature module.
    """

    name = "sectional"
    supports_nodes = True
    supports_edges = True

    def compute(
        self,
        G: nx.Graph,
        *,
        what: str = "both",
        # kept here in case you later want extra knobs; currently unused:
        workdir: Optional[str] = None,
    ) -> CurvatureResult:
        """
        Compute sectional curvature on a NetworkX graph.

        Parameters
        ----------
        G : networkx.Graph
            Undirected graph.
        what : {"node", "edge", "both"}, default "both"
            Which curvatures to return.

        Returns
        -------
        CurvatureResult
            node: Dict[node, float] or None
            edge: Dict[(u, v), float] or None
        """
        node_sc, edge_sc = sectional_backend.compute_sectional(G)

        if what == "node":
            return CurvatureResult(node=node_sc, edge=None)
        elif what == "edge":
            return CurvatureResult(node=None, edge=edge_sc)
        elif what == "both":
            return CurvatureResult(node=node_sc, edge=edge_sc)
        else:
            raise ValueError("Parameter 'what' must be 'node', 'edge', or 'both'")

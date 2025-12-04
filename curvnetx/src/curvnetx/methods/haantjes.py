# src/curvnetx/methods/haantjes.py

from typing import Optional

import networkx as nx

from ..base import CurvatureMethod, CurvatureResult
from ..registry import register_method
from ..backends import mh_backend


@register_method
class HaantjesMethod(CurvatureMethod):
    """
    Haantjes curvature method.

    Uses the combined Menger–Haantjes backend but exposes only
    the Haantjes component.
    """

    name = "haantjes"
    supports_nodes = True
    supports_edges = True

    def compute(
        self,
        G: nx.Graph,
        *,
        what: str = "both",
        script_path: Optional[str] = None,
        workdir: Optional[str] = None,
    ) -> CurvatureResult:
        """
        Compute Haantjes curvature on a NetworkX graph.

        Parameters
        ----------
        G : networkx.Graph
            Undirected graph.
        what : {"node", "edge", "both"}, default "both"
            Which curvatures to return.
        script_path : str, optional
            Path to MengerHaantjesUnweighted.py. If None, the backend
            will search in curvnetx/backends/.
        workdir : str, optional
            Directory for intermediate files. If None, uses a temporary
            directory.
        """
        _, edge_haantjes, _, node_haantjes = mh_backend.compute_menger_haantjes(
            G,
            script_path=script_path,
            workdir=workdir,
        )

        node_curv = node_haantjes if what in ("node", "both") else None
        edge_curv = edge_haantjes if what in ("edge", "both") else None

        return CurvatureResult(node=node_curv, edge=edge_curv)

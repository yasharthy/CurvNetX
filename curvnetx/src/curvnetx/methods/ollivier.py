# src/curvnetx/methods/ollivier.py

from typing import Optional
import networkx as nx

from ..base import CurvatureMethod, CurvatureResult
from ..registry import register_method
from ..backends import ollivier_backend


@register_method
class OllivierMethod(CurvatureMethod):
    """
    Ollivier–Ricci curvature method.

    Uses the external Python backend OR-UnDir.py (as in your original
    compare-curvs pipeline).
    """

    name = "ollivier"
    supports_nodes = True
    supports_edges = True

    def compute(
        self,
        G: nx.Graph,
        *,
        what: str = "both",
        script_path: Optional[str] = None,
        workdir: Optional[str] = None,
        use_edge_weights: bool = False,
    ) -> CurvatureResult:
        """
        Compute Ollivier–Ricci curvature on a NetworkX graph.

        Parameters
        ----------
        G : networkx.Graph
            Undirected graph.
        what : {"node", "edge", "both"}, default "both"
            Which curvatures to return. (The backend always computes both;
            we just filter here.)
        script_path : str, optional
            Optional explicit path to OR-UnDir.py.
        workdir : str, optional
            Directory for intermediate files. If None, uses a temporary
            directory that is cleaned up automatically.
        use_edge_weights : bool, default False
            Whether to treat edges as weighted (EW = 1) when calling the
            backend.
        """
        # Delegate to backend
        edge_curv, node_curv = ollivier_backend.compute_ollivier(
            G,
            script_path=script_path,
            workdir=workdir,
            use_edge_weights=use_edge_weights,
        )

        if what == "node":
            return CurvatureResult(node=node_curv, edge=None)
        elif what == "edge":
            return CurvatureResult(node=None, edge=edge_curv)
        elif what == "both":
            return CurvatureResult(node=node_curv, edge=edge_curv)
        else:
            raise ValueError("Parameter 'what' must be 'node', 'edge', or 'both'")

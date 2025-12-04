# src/curvnetx/methods/forman.py

from typing import Optional
import networkx as nx

from ..base import CurvatureMethod, CurvatureResult
from ..registry import register_method
from ..backends import forman_backend


@register_method
class FormanMethod(CurvatureMethod):
    """
    Forman-Ricci curvature method.

    Uses the external C++ backend (FormanTriangleUndirected).
    """
    name = "forman"
    supports_nodes = True
    supports_edges = True

    def compute(
        self,
        G: nx.Graph,
        *,
        what: str = "both",
        exe_path: Optional[str] = None,
        workdir: Optional[str] = None,
        use_weights: bool = False,
        **kwargs,
    ) -> CurvatureResult:
        # Delegate to backend
        edge_curv, node_curv = forman_backend.compute_forman(
            G,
            exe_path=exe_path,
            workdir=workdir,
            use_weights=use_weights,
        )

        if what == "node":
            return CurvatureResult(node=node_curv, edge=None)
        elif what == "edge":
            return CurvatureResult(node=None, edge=edge_curv)
        elif what == "both":
            return CurvatureResult(node=node_curv, edge=edge_curv)
        else:
            raise ValueError("Parameter 'what' must be 'node', 'edge', or 'both'")

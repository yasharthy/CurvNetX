# src/curvnetx/methods/berc.py

from typing import Optional

import networkx as nx

from ..base import CurvatureMethod, CurvatureResult
from ..registry import register_method
from ..backends import berc_backend


@register_method
class BERCMethod(CurvatureMethod):
    """
    Bakry–Émery Ricci Curvature (BERC) method.

    Node-only curvature, computed via a Wolfram (.wl) backend script.
    """

    name = "berc"
    supports_nodes = True
    supports_edges = False

    def compute(
        self,
        G: nx.Graph,
        *,
        what: str = "node",
        script_path: Optional[str] = None,
        workdir: Optional[str] = None,
    ) -> CurvatureResult:
        """
        Compute BERC on a NetworkX graph.

        Parameters
        ----------
        G : networkx.Graph
            Undirected graph.
        what : {"node", "both"}, default "node"
            BERC is node-only. If "both" is requested, we return node
            curvatures and edge=None.
        script_path : str, optional
            Path to the .wl script. If None, the backend will search for it
            in curvnetx/backends/.
        workdir : str, optional
            Directory for intermediate files. If None, uses a temporary
            directory that is cleaned up automatically.
        """
        node_curv = berc_backend.compute_berc(
            G,
            script_path=script_path,
            workdir=workdir,
        )

        if what in ("node", "both"):
            return CurvatureResult(node=node_curv, edge=None)
        else:
            raise ValueError(
                "BERC is defined only on nodes; 'what' must be 'node' or 'both'."
            )

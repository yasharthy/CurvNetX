"""Node curvature for the unweighted, unnormalized graph Laplacian."""

import networkx as nx

from ..backends.berc_backend import compute_berc
from ..base import CurvatureMethod, CurvatureResult
from ..registry import register_method


@register_method
class BERCMethod(CurvatureMethod):
    name = "berc"
    supports_nodes = True
    supports_edges = False

    def compute(self, G: nx.Graph, *, what: str = "node") -> CurvatureResult:
        if what not in ("node", "both"):
            raise ValueError("Bakry-Emery curvature is defined only on nodes.")
        return CurvatureResult(node=compute_berc(G))

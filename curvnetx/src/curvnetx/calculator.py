# src/curvnetx/calculator.py

from typing import Any, Dict, Tuple, Optional
import networkx as nx

from .base import CurvatureResult
from .registry import get_method, list_methods

Node = Any
Edge = Tuple[Any, Any]


class CurvatureCalculator:
    """
    High-level interface for computing curvature on a NetworkX graph.
    For now, only Forman-Ricci is registered ('forman').
    """

    def __init__(self, G: nx.Graph, *, copy: bool = True):
        self.G = G.copy() if copy else G

    @staticmethod
    def available_methods():
        return list_methods()

    def compute(self, method: str, *, what: str = "both", **kwargs) -> CurvatureResult:
        impl = get_method(method)
        return impl.compute(self.G, what=what, **kwargs)

    def node_curvature(self, method: str, **kwargs) -> Dict[Node, float]:
        res = self.compute(method, what="node", **kwargs)
        if res.node is None:
            raise ValueError(f"Method '{method}' does not provide node curvature")
        return res.node

    def edge_curvature(self, method: str, **kwargs) -> Dict[Edge, float]:
        res = self.compute(method, what="edge", **kwargs)
        if res.edge is None:
            raise ValueError(f"Method '{method}' does not provide edge curvature")
        return res.edge

    def annotate(
        self,
        method: str,
        *,
        prefix: Optional[str] = None,
        node_attr: Optional[str] = None,
        edge_attr: Optional[str] = None,
        **kwargs,
    ) -> CurvatureResult:
        """
        Compute curvature with a given method and annotate the graph in-place
        with node and/or edge attributes.

        Parameters
        ----------
        method : str
            Curvature method name, e.g. "forman", "menger", "ollivier".
        prefix : str, optional
            If provided, attribute names become:
            - node_attr = f"{prefix}_node"
            - edge_attr = f"{prefix}_edge"
            Ignored if node_attr / edge_attr are given explicitly.
        node_attr : str, optional
            Name of the node attribute to store curvature in.
            If None, will be derived from prefix or method.
        edge_attr : str, optional
            Name of the edge attribute to store curvature in.
            If None, will be derived from prefix or method.
        **kwargs :
            Extra arguments passed through to the method's compute()
            (e.g. exe_path, workdir, etc.).

        Returns
        -------
        CurvatureResult
            The same curvature values that were annotated.
        """
        impl = get_method(method)

        # Decide attribute names
        if prefix is None:
            prefix = f"curv_{method}"

        if node_attr is None:
            node_attr = f"{prefix}_node"
        if edge_attr is None:
            edge_attr = f"{prefix}_edge"

        # Decide what to compute based on what the method supports
        what: str
        if impl.supports_nodes and impl.supports_edges:
            what = "both"
        elif impl.supports_nodes:
            what = "node"
        elif impl.supports_edges:
            what = "edge"
        else:
            raise ValueError(f"Method '{method}' supports neither nodes nor edges.")

        # Compute once
        res = impl.compute(self.G, what=what, **kwargs)

        # Annotate nodes
        if res.node is not None:
            nx.set_node_attributes(self.G, res.node, node_attr)

        # Annotate edges
        if res.edge is not None:
            nx.set_edge_attributes(self.G, res.edge, edge_attr)

        return res
# src/curvnetx/base.py
from dataclasses import dataclass
from typing import Any, Dict, Tuple, Optional

Node = Any
Edge = Tuple[Any, Any]


@dataclass
class CurvatureResult:
    """
    Container for curvature outputs.

    - node: mapping node -> curvature value (or None)
    - edge: mapping (u, v) -> curvature value (or None)
    """
    node: Optional[Dict[Node, float]] = None
    edge: Optional[Dict[Edge, float]] = None


class CurvatureMethod:
    """
    Abstract base class for a curvature method.
    Concrete methods (Forman, Ollivier, etc.) subclass this.
    """
    # canonical short name, e.g. "forman"
    name: str = ""

    # indicate what this method can return
    supports_nodes: bool = False
    supports_edges: bool = False

    def compute(self, G, *, what: str = "both", **kwargs) -> CurvatureResult:
        """
        Compute curvature on a NetworkX graph G.

        Parameters
        ----------
        G : networkx.Graph
        what : {"node", "edge", "both"}

        Returns
        -------
        CurvatureResult
        """
        raise NotImplementedError

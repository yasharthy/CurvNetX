# src/curvnetx/backends/mh_backend.py

import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, List

import networkx as nx

Node = Any
Edge = Tuple[Any, Any]


class MHBackendError(RuntimeError):
    """Errors raised by the Menger–Haantjes backend."""
    pass


def _resolve_mh_script(explicit_path: Optional[str] = None) -> Path:
    """
    Locate the MengerHaantjesUnweighted.py script.

    Priority:
    1) explicit_path, if given
    2) MengerHaantjesUnweighted.py in backends/
    """
    if explicit_path is not None:
        p = Path(explicit_path)
        if not p.exists():
            raise MHBackendError(f"Menger–Haantjes script not found at {p}")
        return p

    here = Path(__file__).resolve().parent
    candidate = here / "MengerHaantjesUnweighted.py"
    if candidate.exists():
        return candidate

    raise MHBackendError(
        "Could not find MengerHaantjesUnweighted.py. "
        "Place it in curvnetx/backends/ or pass script_path explicitly."
    )


def _prepare_workdir(
    workdir: Optional[str],
) -> Tuple[Path, Optional[tempfile.TemporaryDirectory]]:
    """
    Prepare a working directory for intermediate files.

    If workdir is None, create a TemporaryDirectory (auto-cleaned).
    Otherwise, ensure the directory exists and return it.
    """
    if workdir is None:
        tmp_obj = tempfile.TemporaryDirectory()
        return Path(tmp_obj.name), tmp_obj
    else:
        p = Path(workdir)
        p.mkdir(parents=True, exist_ok=True)
        return p, None


def compute_menger_haantjes(
    G: nx.Graph,
    *,
    script_path: Optional[str] = None,
    workdir: Optional[str] = None,
) -> Tuple[
    Dict[Edge, float],  # edge_menger
    Dict[Edge, float],  # edge_haantjes
    Dict[Node, float],  # node_menger
    Dict[Node, float],  # node_haantjes
]:
    """
    Compute Menger and Haantjes curvature on edges, then aggregate to nodes.

    This mirrors your original compute_mh_and_attach():
      - write edgelist.txt
      - run MengerHaantjesUnweighted.py
      - read MHRC.txt (edges only)
      - aggregate to node means

    Parameters
    ----------
    G : networkx.Graph
        Undirected graph (treated as unweighted).
    script_path : str, optional
        Path to MengerHaantjesUnweighted.py. If None, search in backends/.
    workdir : str, optional
        Directory for intermediate files. If None, uses a temporary directory.

    Returns
    -------
    edge_menger, edge_haantjes, node_menger, node_haantjes
    """
    script = _resolve_mh_script(script_path)
    workdir_path, tmp_obj = _prepare_workdir(workdir)

    # Map str(node) from I/O <-> original node objects
    nodes = list(G.nodes())
    str_to_node: Dict[str, Node] = {}
    for n in nodes:
        key = str(n)
        str_to_node.setdefault(key, n)

    edgelist_path = workdir_path / "edgelist.txt"
    output_path = workdir_path / "MHRC.txt"

    try:
        # 1) Write edgelist.txt (string labels, as in your original pipeline)
        with edgelist_path.open("w") as f:
            for u, v in G.edges():
                f.write(f"{str(u)} {str(v)}\n")

        # 2) Run the curvature script:
        #    python MengerHaantjesUnweighted.py edgelist_path output_path
        cmd = [
            "python",
            str(script),
            str(edgelist_path),
            str(output_path),
        ]

        result = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            msg = (
                f"Menger–Haantjes backend failed with code {result.returncode}\n"
                f"STDOUT:\n{result.stdout}\n"
                f"STDERR:\n{result.stderr}\n"
            )
            raise MHBackendError(msg)

        if not output_path.exists():
            raise MHBackendError(f"MH output file not found: {output_path}")

        # 3) Read MHRC.txt
        # Expected format (per your original attach_edge_mh_curvature):
        #   u v menger haantjes
        edge_menger: Dict[Edge, float] = {}
        edge_haantjes: Dict[Edge, float] = {}

        with output_path.open() as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 4:
                    continue
                u_str, v_str, meng_str, haan_str = parts[:4]
                try:
                    meng_val = float(meng_str)
                    haan_val = float(haan_str)
                except ValueError:
                    continue

                u = str_to_node.get(u_str)
                v = str_to_node.get(v_str)
                if u is None or v is None:
                    continue

                edge_menger[(u, v)] = meng_val
                edge_haantjes[(u, v)] = haan_val

        # 4) Aggregate to node means (like compute_node_mh_from_edges)
        node_menger: Dict[Node, float] = {}
        node_haantjes: Dict[Node, float] = {}

        # For each node, collect incident edge values
        incident_menger: Dict[Node, List[float]] = {n: [] for n in G.nodes()}
        incident_haantjes: Dict[Node, List[float]] = {n: [] for n in G.nodes()}

        for (u, v), meng_val in edge_menger.items():
            incident_menger[u].append(meng_val)
            incident_menger[v].append(meng_val)
        for (u, v), haan_val in edge_haantjes.items():
            incident_haantjes[u].append(haan_val)
            incident_haantjes[v].append(haan_val)

        for n in G.nodes():
            if incident_menger[n]:
                node_menger[n] = sum(incident_menger[n]) / len(incident_menger[n])
            else:
                node_menger[n] = 0.0  # or float("nan"), but you used averages

            if incident_haantjes[n]:
                node_haantjes[n] = sum(incident_haantjes[n]) / len(incident_haantjes[n])
            else:
                node_haantjes[n] = 0.0

        return edge_menger, edge_haantjes, node_menger, node_haantjes

    finally:
        if tmp_obj is not None:
            del tmp_obj

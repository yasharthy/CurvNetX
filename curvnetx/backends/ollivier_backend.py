import math
import subprocess
import sys
import tempfile
from numbers import Real
from pathlib import Path
from typing import Any, Dict, Tuple, Optional

import networkx as nx

Node = Any
Edge = Tuple[Any, Any]


class OllivierBackendError(RuntimeError):
    """Errors raised by the Ollivier–Ricci backend."""
    pass


def _resolve_ollivier_script(explicit_path: Optional[str] = None) -> Path:
    """
    Locate the OR-UnDir.py script.

    Priority
    --------
    1) explicit_path, if given
    2) OR-UnDir.py in this directory
    3) OR-Undir.py in this directory
    """
    if explicit_path is not None:
        p = Path(explicit_path)
        if not p.exists():
            raise OllivierBackendError(f"Ollivier script not found at {p}")
        return p

    here = Path(__file__).resolve().parent
    candidates = [
        here / "OR-UnDir.py",
        here / "OR-Undir.py",
    ]
    for c in candidates:
        if c.exists():
            return c

    raise OllivierBackendError(
        "Could not find OR-UnDir.py / OR-Undir.py script. "
        "Place it in curvnetx/backends/ or pass script_path explicitly."
    )


def _prepare_workdir(
    workdir: Optional[str],
) -> Tuple[Path, Optional[tempfile.TemporaryDirectory]]:
    """
    Prepare a working directory for intermediate files.

    If workdir is None, create a TemporaryDirectory which will be
    cleaned up automatically. Otherwise, ensure the directory exists
    and return it, with tmp_obj = None.
    """
    if workdir is None:
        tmp_obj = tempfile.TemporaryDirectory()
        return Path(tmp_obj.name), tmp_obj
    else:
        p = Path(workdir)
        p.mkdir(parents=True, exist_ok=True)
        return p, None


def compute_ollivier(
    G: nx.Graph,
    *,
    script_path: Optional[str] = None,
    workdir: Optional[str] = None,
    use_edge_weights: bool = False,
) -> Tuple[Dict[Edge, float], Dict[Node, float]]:
    """
    Compute Ollivier–Ricci curvature for an undirected NetworkX graph using
    the external OR-UnDir.py script.

    Parameters
    ----------
    G : networkx.Graph
        Undirected graph. Currently treated as unweighted unless
        use_edge_weights=True.
    script_path : str, optional
        Path to the OR-UnDir.py script. If None, search in backends/.
    workdir : str, optional
        Directory for intermediate files. If None, uses a temporary
        directory and deletes it after the run. If provided, files are
        kept for inspection.
    use_edge_weights : bool, default False
        Use 'weight' as distance. The solver treats lengths below 1e-7
        as zero, so reject these before calling the script.

    Returns
    -------
    edge_curv : Dict[(u, v), float]
        Mapping from edges (as in G) to Ollivier–Ricci curvature.
    node_curv : Dict[node, float]
        Mapping from nodes to Ollivier–Ricci curvature (average of
        incident edge curvatures, matching the original script).
    """
    script = _resolve_ollivier_script(script_path)
    workdir_path, tmp_obj = _prepare_workdir(workdir)

    # Integer IDs preserve labels containing spaces or identical string forms.
    nodes = list(G)
    index = {n: i for i, n in enumerate(nodes)}

    edgelist_path = workdir_path / "edgelist.txt"
    out_edge_path = workdir_path / "ORCE.txt"
    out_node_path = workdir_path / "ORCN.txt"

    try:
        # EW=1 requires a third column with the edge length.
        with edgelist_path.open("w") as ef:
            for u, v, data in G.edges(data=True):
                line = f"{index[u]} {index[v]}"
                if use_edge_weights:
                    length = data.get("weight")
                    if not isinstance(length, Real) or not math.isfinite(length) or length < 1e-7:
                        raise ValueError(
                            f"Edge {(u, v)!r} needs a finite 'weight' length >= 1e-7."
                        )
                    line += f" {float(length)}"
                ef.write(line + "\n")

        # 2. Build and run command
        # OR-UnDir.py CLI (from original script):
        #   sys.argv[1] = EW (0/1) edge-weight flag
        #   sys.argv[2] = edge file
        #   sys.argv[3] = output edge file
        #   sys.argv[4] = output node file
        ew_flag = "1" if use_edge_weights else "0"
        cmd = [
            sys.executable,
            str(script),
            ew_flag,
            str(edgelist_path),
            str(out_edge_path),
            str(out_node_path),
        ]

        result = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            msg = (
                f"Ollivier backend failed with code {result.returncode}\n"
                f"STDOUT:\n{result.stdout}\n"
                f"STDERR:\n{result.stderr}\n"
            )
            raise OllivierBackendError(msg)

        # 3. Parse edge output: u v ricciCurvature
        edge_curv: Dict[Edge, float] = {}
        if not out_edge_path.exists():
            raise OllivierBackendError(f"Edge output file not found: {out_edge_path}")

        with out_edge_path.open() as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 3:
                    continue
                u_str, v_str, curv_str = parts[:3]
                try:
                    curv_val = float(curv_str)
                except ValueError:
                    continue

                i, j = sorted((int(u_str), int(v_str)))
                u, v = nodes[i], nodes[j]
                edge_curv[(u, v)] = curv_val

        # 4. Parse node output: node ricciCurvature rcsum
        node_curv: Dict[Node, float] = {}
        if not out_node_path.exists():
            raise OllivierBackendError(f"Node output file not found: {out_node_path}")

        with out_node_path.open() as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 2:
                    continue
                node_str, curv_str = parts[0], parts[1]
                try:
                    curv_val = float(curv_str)
                except ValueError:
                    continue

                node = nodes[int(node_str)]
                node_curv[node] = curv_val

        return edge_curv, node_curv

    finally:
        # auto-clean only if we used a TemporaryDirectory
        if tmp_obj is not None:
            # Deletion happens when tmp_obj is GC'ed; dropping the ref is enough.
            del tmp_obj

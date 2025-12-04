# src/curvnetx/backends/forman_backend.py

import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Tuple, Optional

import networkx as nx

Node = Any
Edge = Tuple[Any, Any]


class FormanBackendError(RuntimeError):
    pass


def _resolve_forman_binary(explicit_path: Optional[str] = None) -> Path:
    """
    Locate the FormanTriangleUndirected executable.

    Priority:
    1) explicit_path, if given
    2) FormanTriangleUndirected in this directory
    3) FormanTriangleUndirected.exe in this directory
    """
    if explicit_path is not None:
        p = Path(explicit_path)
        if not p.exists():
            raise FormanBackendError(f"Forman binary not found at {p}")
        return p

    here = Path(__file__).resolve().parent
    candidates = [
        here / "FormanTriangleUndirected",
        here / "FormanTriangleUndirected.exe",
    ]
    for c in candidates:
        if c.exists():
            return c

    raise FormanBackendError(
        "Could not find FormanTriangleUndirected binary. "
        "Place it in curvnetx/backends/ or pass exe_path explicitly."
    )


def _prepare_workdir(workdir: Optional[str]) -> Tuple[Path, Optional[tempfile.TemporaryDirectory]]:
    """
    If workdir is None, create a TemporaryDirectory (auto-clean).
    Otherwise, create/use the given directory and don't delete it.
    """
    if workdir is None:
        tmp = tempfile.TemporaryDirectory()
        return Path(tmp.name), tmp
    else:
        p = Path(workdir)
        p.mkdir(parents=True, exist_ok=True)
        return p, None


def compute_forman(
    G: nx.Graph,
    *,
    exe_path: Optional[str] = None,
    workdir: Optional[str] = None,
    use_weights: bool = False,
) -> Tuple[Dict[Edge, float], Dict[Node, float]]:
    """
    Compute Forman-Ricci curvature for an undirected NetworkX graph using
    the external C++ binary FormanTriangleUndirected.

    Parameters
    ----------
    G : networkx.Graph
        Undirected graph. Currently treated as unweighted unless use_weights=True.
    exe_path : str, optional
        Path to the FormanTriangleUndirected executable. If None, search in backends/.
    workdir : str, optional
        Directory for intermediate files. If None, uses a temporary directory and
        deletes it after the run. If provided, files are kept for inspection.
    use_weights : bool, default False
        If True, node/edge weights are expected (not yet implemented in this stub).

    Returns
    -------
    edge_curv : Dict[(u, v), float]
    node_curv : Dict[node, float]
        Curvature values mapped back to the original node labels.
    """
    if use_weights:
        # For now, we assume unweighted; you can extend this later.
        raise NotImplementedError("Weighted Forman curvature not implemented yet")

    # if not nx.is_graphical(nx.to_dict_of_lists(G)):  # light sanity check
    #     pass  # we won't be strict here; assuming user passes a sane undirected graph

    exe = _resolve_forman_binary(exe_path)
    wd, tmp_obj = _prepare_workdir(workdir)

    # Build a deterministic node ordering and index mapping
    nodes = list(G.nodes())
    # Optionally sort to make results reproducible across runs
    # nodes = sorted(G.nodes())
    node_to_idx = {n: i for i, n in enumerate(nodes)}
    idx_to_node = {i: n for n, i in node_to_idx.items()}

    nodelist_path = wd / "nodelist.txt"
    edgelist_path = wd / "edgelist.txt"
    out_edge_path = wd / "FRCE.txt"
    out_node_path = wd / "FRCN.txt"

    try:
        # 1. Write nodelist (just integer IDs, one per line)
        with nodelist_path.open("w") as nf:
            for i in range(len(nodes)):
                nf.write(f"{i}\n")

        # 2. Write edgelist with integer IDs
        with edgelist_path.open("w") as ef:
            for u, v in G.edges():
                i = node_to_idx[u]
                j = node_to_idx[v]
                ef.write(f"{i} {j}\n")

        # 3. Build and run command
        # C++ signature:
        #   argv[1] = nwfl (0/1)  -> node weight flag
        #   argv[2] = node file
        #   argv[3] = ewfl (0/1)  -> edge weight flag
        #   argv[4] = edge file
        #   argv[5] = output edge file
        #   argv[6] = output node file
        cmd = [
            str(exe),
            "0",                         # no node weights
            str(nodelist_path),
            "0",                         # no edge weights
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
                f"Forman binary failed with code {result.returncode}\n"
                f"STDOUT:\n{result.stdout}\n"
                f"STDERR:\n{result.stderr}\n"
            )
            raise FormanBackendError(msg)

        # 4. Parse edge output: NN[i] NN[j] fc
        edge_curv: Dict[Edge, float] = {}
        if not out_edge_path.exists():
            raise FormanBackendError(f"Edge output file not found: {out_edge_path}")

        with out_edge_path.open() as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) != 3:
                    continue
                i_str, j_str, fc_str = parts
                i = int(i_str)
                j = int(j_str)
                u = idx_to_node[i]
                v = idx_to_node[j]
                # store for undirected graph with canonical ordering
                if (u, v) in G.edges:
                    edge_curv[(u, v)] = float(fc_str)
                elif (v, u) in G.edges:
                    edge_curv[(v, u)] = float(fc_str)
                else:
                    # Edge might have been pruned; ignore
                    continue

        # 5. Parse node output: NN[i]  FN[i]  FN[i]/deg
        node_curv: Dict[Node, float] = {}
        if not out_node_path.exists():
            raise FormanBackendError(f"Node output file not found: {out_node_path}")

        with out_node_path.open() as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) != 3:
                    continue
                i_str, fn_sum_str, fn_avg_str = parts
                i = int(i_str)
                node = idx_to_node[i]
                # We treat FN[i]/deg as the node curvature
                node_curv[node] = float(fn_avg_str)

        return edge_curv, node_curv

    finally:
        # auto-clean only if we used a TemporaryDirectory
        if tmp_obj is not None:
            # deletion happens when tmp_obj is GC'ed; deleting ref here is enough
            del tmp_obj

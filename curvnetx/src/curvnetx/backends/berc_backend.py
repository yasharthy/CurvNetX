# src/curvnetx/backends/berc_backend.py

import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import networkx as nx

Node = Any


class BERCBackendError(RuntimeError):
    """Errors raised by the Bakry–Émery Ricci curvature backend."""
    pass


def _resolve_berc_script(explicit_path: Optional[str] = None) -> Path:
    """
    Locate the Wolfram (.wl) script for BERC.

    Priority:
    1) explicit_path, if given
    2) BERC_wrapper_ready.wl in backends/
    3) BERC_UnDir.wl in backends/
    """
    if explicit_path is not None:
        p = Path(explicit_path)
        if not p.exists():
            raise BERCBackendError(f"BERC script not found at {p}")
        return p

    here = Path(__file__).resolve().parent
    candidates = [
        here / "BERC_wrapper_ready.wl",
        here / "BERC_UnDir.wl",
    ]
    for c in candidates:
        if c.exists():
            return c

    raise BERCBackendError(
        "Could not find BERC_wrapper_ready.wl or BERC_UnDir.wl. "
        "Place one in curvnetx/backends/ or pass script_path explicitly."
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


def compute_berc(
    G: nx.Graph,
    *,
    script_path: Optional[str] = None,
    workdir: Optional[str] = None,
) -> Dict[Node, float]:
    """
    Compute Bakry–Émery Ricci curvature (BERC) on nodes of an undirected graph
    using the Wolfram backend, matching the behavior of your original
    compute_berc_and_attach().

    Parameters
    ----------
    G : networkx.Graph
        Undirected graph (treated as unweighted).
    script_path : str, optional
        Path to the .wl script. If None, we look for it in backends/.
    workdir : str, optional
        Directory for intermediate files. If None, uses a temporary directory
        that is cleaned up automatically.

    Returns
    -------
    node_curv : Dict[node, float]
        Mapping from node to its BERC value.
    """
    script = _resolve_berc_script(script_path)
    workdir_path, tmp_obj = _prepare_workdir(workdir)

    # Map str(node) used in edgelist/BERCN.txt back to original nodes
    nodes = list(G.nodes())
    str_to_node: Dict[str, Node] = {}
    for n in nodes:
        key = str(n)
        str_to_node.setdefault(key, n)

    edgelist_path = workdir_path / "edgelist.txt"
    output_path = workdir_path / "BERCN.txt"

    try:
        # 1) Write edgelist.txt exactly as in your original pipeline
        with edgelist_path.open("w") as f:
            for u, v in G.edges():
                f.write(f"{str(u)} {str(v)}\n")

        # 2) Run WolframScript:
        #    wolframscript -file script_path edgelist_path output_path
        cmd = [
            "wolframscript",
            "-file",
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
                f"BERC backend failed with code {result.returncode}\n"
                f"STDOUT:\n{result.stdout}\n"
                f"STDERR:\n{result.stderr}\n"
            )
            raise BERCBackendError(msg)

        # 3) Parse BERCN.txt
        if not output_path.exists():
            raise BERCBackendError(f"BERC output file not found: {output_path}")

        node_curv: Dict[Node, float] = {}
        with output_path.open() as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 2:
                    continue
                node_str, val_str = parts[0], parts[1]
                try:
                    val = float(val_str)
                except ValueError:
                    continue

                node = str_to_node.get(node_str)
                if node is None:
                    continue

                node_curv[node] = val

        return node_curv

    finally:
        if tmp_obj is not None:
            # dropping the reference lets TemporaryDirectory clean up
            del tmp_obj

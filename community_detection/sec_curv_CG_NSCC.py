import pandas as pd
import networkx as nx
import numpy as np

from pathlib import Path
import sys
CURVNETX_ROOT = Path(
    r"C:\Users\yasha\OneDrive - Nanyang Technological University\Research2025\Review Paper\Archive\code\Nov2025\curvnetx")
sys.path.insert(0, str(CURVNETX_ROOT / "src"))
from curvnetx import CurvatureCalculator, list_methods

def curvature_gap(G, curv_attr, comm_attr="block", sample=True):
    within, between = [], []

    for u, v, d in G.edges(data=True):
        val = d[curv_attr]
        cu = G.nodes[u][comm_attr]
        cv = G.nodes[v][comm_attr]
        (within if cu == cv else between).append(val)

    within = np.array(within)
    between = np.array(between)

    k_within  = within.mean()
    k_between = between.mean()

    ddof = 1 if sample else 0
    s_within  = within.std(ddof=ddof)
    s_between = between.std(ddof=ddof)

    sigma = np.sqrt(0.5 * (s_within**2 + s_between**2))
    if sigma == 0:
        return np.nan

    return abs(k_within - k_between) / sigma

"""
===============================================================================================
Start script
===============================================================================================
"""
# Load the data (edges and node features/labels)
edges = pd.read_csv('./data/cora/cora.cites', sep='\t', header=None, names=['target', 'source'])
nodes = pd.read_csv('./data/cora/cora.content', sep='\t', header=None)

# Create an undirected graph
G_cora = nx.from_pandas_edgelist(edges, 'source', 'target', create_using=nx.DiGraph())

# Add node attributes
for i, row in nodes.iterrows():
    G_cora.nodes[row[0]].update({'label': row[1434]})

print(G_cora.number_of_nodes(), G_cora.nodes(data=True))
print(G_cora.number_of_edges(), G_cora.edges(data=True))
print({data['label'] for _, data in G_cora.nodes(data=True)})


# -------------------------------------------------------------
#   USE YOUR EXISTING GRAPH HERE — do NOT create anything new.
# -------------------------------------------------------------
G = G_cora.to_undirected()         # <<< replace this with YOUR variable name
print(G, G.number_of_nodes(), G.number_of_edges(), nx.is_connected(G))
comm_attr = "label"
method = "sectional"
# -------------------------------------------------------------
#   RUN curvature on this single graph
# -------------------------------------------------------------
calc_sec = CurvatureCalculator(G, copy=False)
calc_sec.annotate(method=method)

curv_attr = f"curv_{method}_edge"
gap = curvature_gap(G, curv_attr=curv_attr, comm_attr=comm_attr, sample=True)
print(f"Curvature Gap for {method} = {gap}")

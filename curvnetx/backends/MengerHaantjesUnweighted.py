"""
==================================
Program to compute Menger and Haantjes curvature for edges in unweighted and
undirected network.
Originally written by: Areejit Samal
Reference:
(1) A. Samal, H.K. Pharasi, S. J. Ramaia, H. Kannan, E. Saucan, J. Jost & A. Chakraborti, Network geometry and market instability, R. Soc. Open Sci. 8: 201734 (2021).
(2) E. Saucan, A. Samal & J. Jost. A simple differential geometry for complex networks. Network Science, 1-28 (2020). doi:10.1017/nws.2020.42.
(3) E. Saucan, A. Samal & J. Jost, A Simple Differential Geometry for Networks and Its Generalizations In: H. Cherifi, S. Gaito, J. Mendes, E. Moro, L. Rocha (Eds) Complex Networks and Their Applications VIII. COMPLEX NETWORKS 2019. Studies in Computational Intelligence, Vol. 881. Springer.

Input 1: Edge_file
Input 2: Out_file
==================================
"""
"""
Modified by: Yasharth Yadav (24 Nov 2025)
The script can work with files with empty space delimiters.
Optimized for speed.
"""

import networkx as nx
import math
import sys
import igraph as ig

# Creating the undirected and unweighted graph from edge file
print ("-"*25)
G = nx.Graph()
count=0
for i in open(sys.argv[1], 'r'):
	e = i.strip().split()
	if e[0]!=e[1]:
		G.add_edge(e[0], e[1], weight = 1)
	if e[0]==e[1]:
		count += 1

nnodes=G.number_of_nodes()
nedges=G.number_of_edges()
print ("Graph has \"%d\" nodes and \"%d\" edges"%(nnodes,nedges))
print ("Number of self edges is %d"%(count))
print ("-"*25)

print("Started computing Menger and Haantjes curvature of each edge ...")

# ---------- BUILD IGRAPH GRAPH FROM NETWORKX G ----------
nodes = list(G.nodes())
node2idx = {n: i for i, n in enumerate(nodes)}
idx2node = nodes  # list index -> original label

g = ig.Graph(
    n=len(nodes),
    edges=[(node2idx[u], node2idx[v]) for u, v in G.edges()],
    directed=False
)

# CurvNetX uses the reciprocal circumradius of a unit equilateral triangle.
mt = math.sqrt(3)

# ---------- MAIN LOOP USING IGRAPH PATH ENUMERATION ----------
with open(sys.argv[2], "w") as RE:
    for e in g.es:
        ui, vi = e.tuple  # igraph vertex indices

        # count simple paths of length 1..4 between ui and vi
        counts = [0, 0, 0, 0, 0]  # index by path length

        # igraph paths are vertex index lists; use cutoff=4 for speed
        paths = g.get_all_simple_paths(ui, to=vi, cutoff=4)
        for p in paths:
            L = len(p) - 1  # number of edges
            if 1 <= L <= 4:
                counts[L] += 1

        mce = counts[2] * mt
        hce = (
            counts[1] * 0.0 +
            counts[2] * math.sqrt(1) +
            counts[3] * math.sqrt(2) +
            counts[4] * math.sqrt(3)
        )

        u_label = idx2node[ui]
        v_label = idx2node[vi]
        RE.write(f"{u_label}\t{v_label}\t{mce:.17g}\t{hce:.6f}\n")

print("-" * 25)

from pathlib import Path
import sys
CURVNETX_ROOT = Path(
    r"C:\Users\yasha\OneDrive - Nanyang Technological University\Research2025\Review Paper\Archive\code\Nov2025\curvnetx")
sys.path.insert(0, str(CURVNETX_ROOT / "src"))

import networkx as nx
from curvnetx import CurvatureCalculator
from statistics import mean


# ------------------------------------------------------------
# 1) Two-block SBM generator
# ------------------------------------------------------------

def generate_two_block_sbm(n1=20, n2=20, p_in=0.1, p_out=0.01, seed=0):
    """
    Simple 2-block stochastic block model with:
      - sizes: n1, n2
      - p_in:  intra-community edge prob
      - p_out: inter-community edge prob

    Adds node attribute:
      - 'true_block' in {0, 1}
    """
    sizes = [n1, n2]
    probs = [
        [p_in,  p_out],
        [p_out, p_in ],
    ]
    G = nx.stochastic_block_model(sizes, probs, seed=seed)
    return G

def generate_three_block_sbm(n1=20, n2=20, n3=20, p_in=0.1, p_out=0.01, seed=0):
    sizes = [n1, n2, n3]
    probs = [
        [p_in,  p_out, p_out],
        [p_out, p_in, p_out ],
        [p_out, p_out, p_in ],
    ]
    G = nx.stochastic_block_model(sizes, probs, seed=seed)

    # # annotate true community labels
    # block_labels = {}
    # for i in range(n1):
    #     block_labels[i] = 0
    # for j in range(n1, n1 + n2):
    #     block_labels[j] = 1

    # nx.set_node_attributes(G, block_labels, "true_block")
    return G


# ------------------------------------------------------------
# 2) ORC-based pruning (Algorithm 1 without preferential attachment)
# ------------------------------------------------------------

def orc_pruning(G, edge_attr="orc_edge", return_history=False):
    """
    ORC-based edge removal:

      1. Compute ORC on all edges.
      2. While there exists an edge with negative ORC:
            - remove the most negatively curved edge
            - recompute ORC on the pruned graph
      3. Return:
            - pruned graph H and its connected components
            - (optionally) a list of iteration snapshots

    If return_history is True, history is a list of dicts:
        {
            "iter": <int>,
            "graph": <nx.Graph snapshot>,
            "curvatures": { (u, v): k_ij, ... },
            "removed_edge": (u, v) or None (on final iteration)
        }
    """
    H = G.copy()
    history = [] if return_history else None

    cnt = 0
    while True:
        cnt += 1
        print(f"[ORC] Total iterations: {cnt}")

        # compute ORC on the current graph H
        calc = CurvatureCalculator(H, copy=True)
        calc.annotate(method="ollivier", prefix="orc")  # adds 'orc_edge'
        H = calc.G

        curvatures = nx.get_edge_attributes(H, edge_attr)
        if not curvatures:
            if return_history:
                history.append({
                    "iter": cnt,
                    "graph": H.copy(),
                    "curvatures": curvatures.copy(),
                    "removed_edge": None,
                })
            break

        # edge with minimum (most negative) curvature
        (u, v), k_min = min(curvatures.items(), key=lambda kv: kv[1])

        # store snapshot *before* potentially stopping
        if return_history:
            history.append({
                "iter": cnt,
                "graph": H.copy(),
                "curvatures": curvatures.copy(),
                "removed_edge": (u, v),
            })

        # stop once all curvatures are non-negative
        if k_min >= 0:
            break

        # remove the most negatively curved edge and repeat
        H.remove_edge(u, v)

    components = [set(c) for c in nx.connected_components(H)]

    if return_history:
        return H, components, history
    else:
        return H, components


# ------------------------------------------------------------
# 3) Preferential attachment based on *inter-community ORC*
# ------------------------------------------------------------

def avg_intercommunity_orc(G_orc, S, B, edge_attr="orc_edge"):
    vals = []
    for u in S:
        if u not in G_orc:
            continue
        for v in G_orc.neighbors(u):
            if v in B:
                data = G_orc[u][v]
                if edge_attr in data:
                    vals.append(data[edge_attr])
    if not vals:
        return None
    return mean(vals)


def preferential_attachment_orc(
    G_orc,
    H_pruned,
    components,
    k,
    edge_attr="orc_edge",
    label_attr="orc_comm",
):
    """
    Preferential attachment step:

      1. Identify k largest components as "big" communities.
      2. For each smaller component S:
           - for each big community B_j, compute average inter-community ORC
             in the *original* graph G_orc between S and B_j
           - attach S to the big community with the highest average ORC
      3. Write final community labels on H nodes (label_attr).
    """
    H = H_pruned.copy()
    # --- 1. choose k largest components as base communities ---
    comps_sorted = sorted(components, key=len, reverse=True)
    base_comps = comps_sorted[:k]              # big communities
    small_comps = comps_sorted[k:]             # to be attached

    base = {cid: set(nodes) for cid, nodes in enumerate(base_comps)}

    # --- 2. attach each small component using inter-community ORC ---
    for S in small_comps:
        best_cid = None
        best_score = float("-inf")

        for cid, B in base.items():
            score = avg_intercommunity_orc(G_orc, S, B, edge_attr=edge_attr)
            if score is None:
                continue
            if score > best_score:
                best_score = score
                best_cid = cid

        # Fallback if S has no ORC edges to any big community:
        if best_cid is None:
            best_cid = max(base.keys(), key=lambda c: len(base[c]))

        base[best_cid] |= S

    # --- 3. write labels back to H ---
    node2comm = {}
    for cid, nodes in base.items():
        for n in nodes:
            node2comm[n] = cid

    # In case H has isolated nodes not in any component sets, assign them too
    for n in H.nodes():
        if n not in node2comm:
            cid = max(base.keys(), key=lambda c: len(base[c]))
            node2comm[n] = cid
            base[cid].add(n)

    # annotate nodes in H
    for n, cid in node2comm.items():
        H.nodes[n][label_attr] = cid

    final_comms = [nodes for _, nodes in sorted(base.items())]
    return H, final_comms

#     return H_final, communities
def orc_communities_with_pa(
    G,
    k,
    edge_attr="orc_edge",
    label_attr="orc_comm",
    return_history=False,
):
    """
    Full pipeline:

      - Compute ORC on the *original* graph once (for inter-community scores).
      - Run ORC pruning on a copy to remove negative-curvature edges.
      - Run preferential attachment to get exactly k communities.

    Returns a dict with:
      - "G_orc":     original graph with ORC on edges
      - "H_pruned":  pruned graph before PA (with ORC from last iteration)
      - "H_final":   graph after PA with node labels (label_attr)
      - "components": connected components of H_pruned
      - "communities": final communities after PA
      - "history":   optional pruning history (if return_history=True)
    """
    # ORC on original graph (for inter-community scores)
    G_orc = G.copy()
    calc_full = CurvatureCalculator(G_orc, copy=True)
    calc_full.annotate(method="ollivier", prefix="orc")  # adds 'orc_edge'
    G_orc = calc_full.G

    # ORC-based pruning on a separate copy
    H0 = G.copy()
    if return_history:
        H_pruned, comps, history = orc_pruning(
            H0, edge_attr=edge_attr, return_history=True
        )
    else:
        H_pruned, comps = orc_pruning(
            H0, edge_attr=edge_attr, return_history=False
        )
        history = None

    # preferential attachment step
    H_final, communities = preferential_attachment_orc(
        G_orc,
        H_pruned,
        comps,
        k=k,
        edge_attr=edge_attr,
        label_attr=label_attr,
    )

    return {
        "G_orc": G_orc,
        "H_pruned": H_pruned,
        "H_final": H_final,
        "components": comps,
        "communities": communities,
        "history": history,
    }

def make_clustered_subgraph(G, communities, label_attr="cluster_comm"):
    """
    Given:
      - G: a NetworkX graph
      - communities: list of sets of nodes (e.g. from preferential_attachment_orc)

    Returns:
      - H_clustered: copy of G where all inter-community edges are removed.
        Also annotates nodes with label_attr = community id.
    """
    # Copy the original graph structure
    H = G.copy()

    # Build node -> community id map
    node2comm = {}
    for cid, nodes in enumerate(communities):
        for n in nodes:
            node2comm[n] = cid

    # Label nodes (optional, but nice for plotting)
    nx.set_node_attributes(H, node2comm, label_attr)

    # Remove edges that connect different communities
    for u, v in list(H.edges()):
        if node2comm.get(u) != node2comm.get(v):
            H.remove_edge(u, v)

    return H

if __name__ == "__main__":
    # 1) generate a 2-component SBM with true labels
    G = generate_two_block_sbm(n1=20, n2=20, p_in=0.2, p_out=0.01, seed=0)

    # 2–4) run the full pipeline
    results = orc_communities_with_pa(G, k=2, return_history=True)

    G_orc     = results["G_orc"]      # original graph with ORC on edges
    H_pruned  = results["H_pruned"]   # pruned graph before PA (with ORC)
    H_final   = results["H_final"]    # graph after PA with labels
    comps     = results["components"]
    comms     = results["communities"]
    history   = results["history"]    # list of pruning iterations (optional)

    print(f"Original graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    print(f"Pruned graph:   {H_pruned.number_of_nodes()} nodes, {H_pruned.number_of_edges()} edges")
    print(f"Final graph:    {H_final.number_of_nodes()} nodes, {H_final.number_of_edges()} edges")

    for i, c in enumerate(comms):
        print(f"Community {i}: {len(c)} nodes")

    # For visualizations, you now have:
    # - G           with node['true_block']
    # - G_orc       with edge['orc_edge'] (original geometry)
    # - H_pruned    with edge['orc_edge'] after final pruning iteration
    # - H_final     with node['orc_comm'] labels
    # - history     if you want intermediate states

# if __name__ == "__main__":
#     # 1) generate a 2-component SBM
#     G = generate_two_block_sbm(n1=40, n2=40, p_in=0.7, p_out=0.1, seed=0)
#     # 2–3) detect exactly 2 communities using ORC + PA
#     H, comms = orc_communities_with_pa(G, k=2)

#     print(f"Original graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
#     print(f"Pruned graph:   {H.number_of_nodes()} nodes, {H.number_of_edges()} edges")
#     for i, c in enumerate(comms):
#         print(f"Community {i}: {len(c)} nodes")

#     # Node labels are in H.nodes(data=True) under 'orc_comm'

#     # It took 20 mins for n1=40, n2=40, p_in=0.7, p_out=0.1, seed=0. 

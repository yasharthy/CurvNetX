import networkx as nx
import itertools as it
import torch


def create_spl_matrix(G):
    nodes = list(G.nodes)
    num_nodes = len(nodes)
    node_index = {node: idx for idx, node in enumerate(nodes)}

    # Initialize the SPL matrix with infinities
    spl_matrix = torch.full((num_nodes, num_nodes), float('inf'))

    for i, j in it.combinations(G.nodes, r=2):
        try:
            spl = nx.shortest_path_length(G, i, j, weight=None)
        except nx.NetworkXNoPath:
            spl = float('inf')  # If no path exists, set to infinity
        idx_i, idx_j = node_index[i], node_index[j]
        spl_matrix[idx_i, idx_j] = spl
        spl_matrix[idx_j, idx_i] = spl

    for i in range(num_nodes):
        spl_matrix[i, i] = 0

    return spl_matrix, node_index


def rho_for_triples_torch(spl_matrix, idx_combinations):
    # spl_matrix is a tensor of num_graphs X num_nodex X num_nodes
    chunk_size = max(1, len(idx_combinations) // 50)
    all_rho_3 = []

    for start in range(0, len(idx_combinations), chunk_size):
        end = start + chunk_size
        chunk = idx_combinations[start:end]
        d_12 = spl_matrix[:, chunk[:, 0], chunk[:, 1]]
        d_13 = spl_matrix[:, chunk[:, 0], chunk[:, 2]]
        d_23 = spl_matrix[:, chunk[:, 1], chunk[:, 2]]

        r1 = 0.5 * (d_12 + d_13 - d_23)
        r2 = 0.5 * (d_12 + d_23 - d_13)
        r3 = 0.5 * (d_13 + d_23 - d_12)

        # Create a mask for points lying on a geodesic
        mask = (r1 == 0) | (r2 == 0) | (r3 == 0)

        d_1i = spl_matrix[:, chunk[:, 0], :]
        d_2i = spl_matrix[:, chunk[:, 1], :]
        d_3i = spl_matrix[:, chunk[:, 2], :]

        mtx = torch.stack([d_1i/r1.unsqueeze(2), d_2i/r2.unsqueeze(2), d_3i/r3.unsqueeze(2)], dim=0)
        max_vals = torch.max(mtx, dim=0)[0]

        rho_3 = torch.min(max_vals, dim=2)[0]
        # Set rho_3 to 1.0 where points lie on a geodesic
        rho_3[mask] = 1.0
        all_rho_3.append(rho_3)

    return torch.cat(all_rho_3, dim=1)

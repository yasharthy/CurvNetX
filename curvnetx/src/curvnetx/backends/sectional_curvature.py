import networkx as nx
import itertools as it
import pandas as pd
import numpy as np
import torch
from scipy.stats import norm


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

#Compute rho for three points
def rho_for_triples_torch(spl_matrix, idx_combinations):
    # spl_matrix is a tensor of num_graphs X num_nodex X num_nodes
    chunk_size = int(len(idx_combinations)/50)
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
        rho_3 = rho_3
        all_rho_3.append(rho_3)
 
    return torch.cat(all_rho_3, dim=1)

def sec_curv_for_graph_torch(spl_matrix, node_index):
    num_nodes = len(node_index)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    # print(f"Using device: {device}")
    spl_matrix = spl_matrix.to(device)

    node_combinations = torch.tensor(list(it.combinations(range(num_nodes), r=3)), device=spl_matrix.device)
 
    rho_values = rho_for_triples_torch(spl_matrix, node_combinations) 
    #WARNING: nan values are possible in the above. Be careful while averaging the values.    
    return rho_values

"""
Merge sectional code with existing TDA-based codes
"""
def approx_lte(x, y):
    return x <= y or np.isclose(x, y, rtol = 0)

def generate_filt_graphs(rips_complex, input_filt_val_list = [1.0]):
    simplex_tree = rips_complex.create_simplex_tree(max_dimension = 1)
    G = nx.Graph()
    simplex_tree_filt_generator = simplex_tree.get_filtration()

    #Add nodes to the graph
    for simplex, filt_val in simplex_tree_filt_generator:
        if len(simplex) == 1:
            G.add_node(simplex[0])
        else:
            temp_edge = (simplex, filt_val)
            break
    
    #Add edges at each input filtration value and yield the resulting graph
    for input_filt_val in input_filt_val_list:
        try:
            if approx_lte(temp_edge[1], input_filt_val):
                G.add_edge(temp_edge[0][0], temp_edge[0][1])
            else:
                yield G
                continue

            for simplex, filt_val in simplex_tree_filt_generator:
                if approx_lte(filt_val, input_filt_val):
                    G.add_edge(simplex[0], simplex[1])
                else:
                    temp_edge = (simplex, filt_val)
                    break
            yield G
        except:
            yield G

def graphs_equal(graph1, graph2):
    return (graph1.adj == graph2.adj and graph1.nodes == graph2.nodes and graph1.graph == graph2.graph)

def generate_sec_curv_lists(rips_complex, input_filt_val_list = np.linspace(0, 4, 10)):
    filtered_graph_generator = generate_filt_graphs(rips_complex, input_filt_val_list)
    temp_G = next(filtered_graph_generator).copy()
    # print(temp_G)
    spl_matrix, node_index = create_spl_matrix(temp_G)
    temp_curv_list = sec_curv_for_graph_torch(spl_matrix.unsqueeze(0), node_index)
    yield temp_curv_list.squeeze()

    for G in filtered_graph_generator:
        # print(G)
        if graphs_equal(G, temp_G):
            # print("Graphs equal")
            yield temp_curv_list.squeeze()
        else:
            temp_G = G.copy()
            spl_matrix, node_index = create_spl_matrix(temp_G)
            temp_curv_list = sec_curv_for_graph_torch(spl_matrix.unsqueeze(0), node_index)
            yield temp_curv_list.squeeze()


"""
Functions to visualize sectional curvature
"""
# Apply bounded KDE to sectional curvature distribution 
# https://towardsdatascience.com/bounded-kernel-density-estimation-2082dff3f47f

def silverman_bandwidth(x_data: np.ndarray) -> float:
    return (4/(3*x_data.shape[0]))**0.2 * np.std(x_data)


def basic_kde(x_data: np.ndarray, x_prediction: np.ndarray, h) -> np.ndarray:
    """Perform Gaussian Kernel Density Estimation.

    Args:
        x_data: Sample points drawn from the distribution to estimate.
          Numpy array of shape (N,)
        x_prediction: Points at which to evaluate the density estimate.
          Numpy array of shape (N,)

    Returns:
        Densities evaluated at `x_prediction` by averaging gaussian kernels
          around `x_data`. Numpy array of shape (N,)
    """
    pdf_values = norm.pdf(x_prediction.reshape(1, -1),
                          loc=x_data.reshape(-1, 1),
                          scale=h)
    densities = np.mean(pdf_values, axis=0)
    return densities

def reflective_kde(x_data: np.ndarray, x_prediction: np.ndarray) -> np.ndarray:
    h = silverman_bandwidth(x_data)  # Compute before adding reflected data
    x_data_augmented = np.stack((-x_data, x_data, 2-x_data))
    reflective_densities = basic_kde(x_data_augmented, x_prediction, h)
    # Discard left and right reflected samples and normalize density by 1/3
    return 3 * reflective_densities 


"""
Example usage
"""
import time
import os

if __name__ == "__main__":
    # Check if GPU is available
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    device = "cpu"
    print(f"Using device: {device}")
    torch.cuda.empty_cache()
    G = nx.erdos_renyi_graph(200, 0.05)
    start = time.time()

    spl_matrix, node_index = create_spl_matrix(G)
    spl_matrix = torch.stack([spl_matrix for _ in range(10)], dim=0)
    spl_matrix = spl_matrix.to(device)
    print(spl_matrix.shape)
    rho_3 = sec_curv_for_graph_torch(spl_matrix, node_index)
    print(rho_3)
    print(rho_3.device)

    print(time.time() - start)

"""
Some notes about the computational aspects of the code
1. For a graph with 500 nodes, and chunk size of 1035425, the code runs on a GPU in 10 seconds,
and 53 seconds on a CPU.
2. For a graph with 1000 nodes, and chunk size of 332334, the code runs on a GPU in 80 seconds,
and 780 seconds on a CPU.
3. 

"""
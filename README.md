# CurvNetX

CurvNetX computes seven discrete curvatures on simple, undirected NetworkX
graphs. It accompanies *Foundations of Curvature-Based Geometric Data
Analysis* by Yasharth Yadav and Kelin Xia.

- [Curvature examples](examples/README.md) show node and edge values on two
  random graphs, including how to use edge weights.
- [Community structure](community_structure/README.md) covers the 21 networks
  in Tables 4–6 and the football network in Figure 10.

## Setup

Clone the repository and create the Conda environment with Python 3.12
and NetworkX 3.1.

```sh
git clone https://github.com/yasharthy/CurvNetX.git
cd CurvNetX
conda env create -f environment.yml
conda activate curvnetx
python -m pip install -e . --no-deps
```

The quick start below needs only Python and the installed packages.
For Forman–Ricci curvature, used in both the examples and the community
experiments, build the executable once with a C++11 compiler. With GCC,
run this command from the repository root. On Windows, append `.exe` to
the output filename.

```sh
g++ -O2 -std=c++11 curvnetx/backends/FormanTriangleUndirected.cpp -o curvnetx/backends/FormanTriangleUndirected
```

## Quick start

A unit triangle has circumradius 1/√3. Its reciprocal gives the Menger
curvature √3 on each edge. The Bakry–Émery curvature is 2.5 at every node.

```python
import networkx as nx
from curvnetx import CurvatureCalculator

G = nx.complete_graph(3)
calc = CurvatureCalculator(G)

result = calc.compute("menger")
print(result.edge[0, 1])               # 1.7320508075688772
print(calc.node_curvature("berc")[0])  # 2.5
```

`compute` returns a `CurvatureResult` with dictionaries keyed by node
labels (`result.node`) and edge pairs in `G.edges()` (`result.edge`).
Bakry–Émery curvature is defined only on nodes, so its `edge` field is
`None`. Use `calc.node_curvature(...)` or `calc.edge_curvature(...)` to
get just one dictionary.

To store values on the graph, use `calc.annotate("menger")`. This adds
`curv_menger_node` and `curv_menger_edge` attributes to `calc.G`. The
calculator works on a copy by default. Use `CurvatureCalculator(G, copy=False)`
to annotate the original graph.

## Methods

Use a simple undirected graph without self-loops. Pass a method name
from the table to `compute`, or call `calc.available_methods()` to list them.

| Method | Definition used in CurvNetX | References |
| --- | --- | --- |
| `berc` | Bakry–Émery curvature at infinite dimension with the unnormalized graph Laplacian | [Bakry & Émery](https://www.numdam.org/item/SPS_1985__19__177_0/), [Cushing et al.](https://arxiv.org/abs/2102.08687) |
| `forman` | Forman–Ricci curvature with triangular faces | [Forman](https://doi.org/10.1007/s00454-002-0743-x), [Samal et al.](https://doi.org/10.1038/s41598-018-27001-3) |
| `haantjes` | Sum of √(ℓ − 1) over simple paths of length ℓ ≤ 4 between the endpoints of each edge | [Saucan, Samal & Jost](https://arxiv.org/abs/1910.06258) |
| `menger` | √3 times the number of triangles containing the edge | [Menger](https://doi.org/10.1007/978-3-7091-6110-4_22), [Saucan, Samal & Jost](https://doi.org/10.1017/nws.2020.42) |
| `ollivier` | Ollivier–Ricci curvature with idleness 0.5 and the remaining mass distributed uniformly among neighbors | [Ollivier](https://doi.org/10.1016/j.jfa.2008.11.001), [Ni et al.](https://doi.org/10.1109/INFOCOM.2015.7218668) |
| `resistance` | Node and edge curvature from effective resistance on a connected graph | [Devriendt & Lambiotte](https://doi.org/10.1088/2632-072X/ac730d) |
| `sectional` | Mean sectional curvature over vertex triples containing the node or edge, using unweighted shortest paths | [Joharinad & Jost](https://doi.org/10.1016/j.aim.2019.106813), Yadav & Xia, §3.3 |

For isolated nodes, Bakry–Émery, Menger and Haantjes return 0, Forman
returns 3 and Ollivier omits the node. Sectional curvature returns
`NaN` when no valid triple exists.

### Edge weights

Only Ollivier and resistance curvature use edge weights.

- **Ollivier** uses unit lengths by default. To use distances, pass
  `use_edge_weights=True`. Each edge needs a finite `weight` of at least `1e-7`.
- **Resistance** interprets `weight` as conductance by default. Use
  positive conductances. Missing weights count as one. Pass `weight=None`
  for unit conductances, as in the community experiments.

## Citation and attribution

If you use CurvNetX in research, please cite Yasharth Yadav and Kelin Xia,
*Foundations of Curvature-Based Geometric Data Analysis*, and the relevant
method references above.

- **Forman and Ollivier.** Areejit Samal's Forman program and the Ollivier
  implementation are available in [Curvature-FCN-Aging](https://github.com/asamallab/Curvature-FCN-Aging).
  The Ollivier implementation adapts Chien-Chun Ni's
  [GraphRicciCurvature](https://github.com/saibalmars/GraphRicciCurvature).
- **Menger and Haantjes.** Yasharth Yadav adapted Areejit Samal's
  [FinNetIndicators](https://github.com/asamallab/FinNetIndicators)
  implementation to enumerate paths with igraph.
- **Bakry–Émery.** CurvNetX implements the eigenvalue method of Cushing
  et al. independently in Python. Related implementations include
  [Florentin Münch's calculation](https://sites.google.com/view/florentin-muench/graph-curvature)
  and [Curvature-BERC](https://github.com/asamallab/Curvature-BERC)
  by [Mondal et al.](https://doi.org/10.1093/comnet/cnae019).
- **Resistance and sectional.** Yasharth Yadav wrote both implementations.

The original CurvNetX code is available under the [MIT licence](LICENSE).
See [third-party notices](THIRD_PARTY_NOTICES.md) for source files,
associated publications and licence texts, and [data credits and terms](community_structure/README.md#data-credits-and-terms)
for the network datasets.

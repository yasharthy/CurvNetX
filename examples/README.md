# Curvature examples

These examples compute all seven curvatures on two connected graphs.
Browse the saved values below or [install CurvNetX and build Forman](../README.md#setup)
and run the following command from the repository root.

```sh
python examples/run_examples.py
```

The [script](run_examples.py) regenerates the four CSVs and
[software versions](outputs/versions.json) in `examples/outputs/`.

| Graph | Generator and seeds | Node values | Edge values |
| --- | --- | --- | --- |
| Unweighted, integer labels | `nx.gnm_random_graph(n=20, m=40, seed=0)` | [20 nodes](outputs/gnm_nodes.csv) | [40 edges](outputs/gnm_edges.csv) |
| Weighted, string labels | `nx.barabasi_albert_graph(n=10, m=2, seed=1)` | [10 nodes](outputs/weighted_nodes.csv) | [16 edges](outputs/weighted_edges.csv) |

The first graph samples 40 edges uniformly. The second uses preferential
attachment. To assign weights, the script visits the second graph’s edges
in sorted order and draws integers from 1 to 4 using a single
`random.Random(2)` generator. It then renames the nodes `v0` through `v9`.

## Reading the files

The node files list the seven curvatures for each `node`. The edge files
list each undirected pair `u, v` once, with six curvatures because
Bakry–Émery (`berc`) applies only to nodes.

Columns named after a method use **unit weights** in both examples.
The weighted edge file includes the input `weight`. Two additional columns
in both weighted files show what happens when the same weights represent
lengths for Ollivier or conductances for resistance.

| Column | Calculator call |
| --- | --- |
| `ollivier` | `calc.compute("ollivier")` |
| `ollivier_length` | `calc.compute("ollivier", use_edge_weights=True)` |
| `resistance` | `calc.compute("resistance", weight=None)` |
| `resistance_conductance` | `calc.compute("resistance", weight="weight")` |

## Check one edge

In the [unweighted edge file](outputs/gnm_edges.csv), nodes 0 and 17
have one common neighbor, 19. That triangle contributes √3 to the
Menger curvature of edge `(0, 17)`. You can retrieve the same value
directly or save it as an attribute on the calculator's graph.

```python
import networkx as nx
from curvnetx import CurvatureCalculator

G = nx.gnm_random_graph(n=20, m=40, seed=0)
calc = CurvatureCalculator(G)
result = calc.annotate("menger")
print(result.edge[0, 17])                        # 1.7320508075688772
print(calc.G.edges[0, 17]["curv_menger_edge"])  # 1.7320508075688772
```

In the [weighted edge file](outputs/weighted_edges.csv), edge
`(v0, v4)` has weight 3. Its Ollivier curvature changes from 0.075 to
0.200 when the weights give lengths. Its resistance curvature changes
from −1.4654 to −2.3502 when the weights give conductances.

The CSVs preserve the values returned by the library. Ollivier and
Haantjes values are rounded to six decimal places.

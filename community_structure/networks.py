"""Inputs for the community experiments in Tables 4–6."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

import networkx as nx


DATA = Path(__file__).resolve().parent / "data"
MICHIGAN = "https://websites.umich.edu/~mejn/netdata/"
SCHOOLS = (
    "https://raw.githubusercontent.com/PhilChodrow/HypergraphModularity/"
    "f43f6ed7cbe4f774dc9aeccb903547de40475d8b/data/"
)
CHECKSUMS = {
    "football.zip": "147081ba047c919782896b26852f812e65880a9e52f69070069f950eea90c396",
    "polblogs.zip": "e047df21736fef9037f0450f7d3756ecb16a8e347417723181c0f7e493021ddb",
    "hyperedges-contact-primary-school-classes.txt": "b3aa6d27740665bcbd2b7c26ce82878be26a46e58b130112c22e37657eb22bae",
    "node-labels-contact-primary-school-classes.txt": "0af10d34685f0c3caf56631ac290a838ef884317f56d7419208b7c22baedbefd",
    "hyperedges-contact-high-school-classes.txt": "487d6f265f69706fd926cfbcfaea9eebafab8abc35e4fac574a72544118563b6",
    "node-labels-contact-high-school-classes.txt": "a429e9a9f7fd12f9d586dd06fd9803a821b7a09afdd55536543a5a3c3382741b",
}


def prepare_data():
    """Download missing files and verify cached files even on offline runs."""
    DATA.mkdir(exist_ok=True)
    for name, expected in CHECKSUMS.items():
        path = DATA / name
        if path.exists():
            content = path.read_bytes()
        else:
            if name.endswith(".zip"):
                url = MICHIGAN + name
            else:
                folder = name[name.index("contact-"):-4]
                url = f"{SCHOOLS}{folder}/{name}"
            print(f"Downloading {name}", flush=True)
            request = Request(url, headers={"User-Agent": "CurvNetX/0.1 (research data download)"})
            with urlopen(request, timeout=60) as response:
                content = response.read()
        if sha256(content).hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {name}. Check the source before continuing.")
        if not path.exists():
            path.write_bytes(content)


def school(level):
    """Project each contact group to all pairs, preserving contact counts."""
    suffix = f"contact-{level}-school-classes.txt"
    labels = (DATA / f"node-labels-{suffix}").read_text().split()
    counts = Counter()
    with (DATA / f"hyperedges-{suffix}").open() as f:
        for row in f:
            nodes = sorted(int(i) - 1 for i in row.split(",") if i.strip())
            counts.update(combinations(nodes, 2))
    graph = nx.Graph()
    graph.add_nodes_from((i, {"label": int(label)}) for i, label in enumerate(labels))
    graph.add_weighted_edges_from((u, v, count) for (u, v), count in counts.items())
    return graph


def michigan(name):
    with ZipFile(DATA / f"{name}.zip") as archive:
        gml = archive.read(f"{name}.gml").decode("ascii")
    if name == "football":
        return nx.parse_gml(gml.splitlines())

    # Read reciprocal links as parallel undirected edges before simplifying.
    gml = gml.replace("directed 1", "directed 0\n  multigraph 1", 1)
    graph = nx.convert_node_labels_to_integers(nx.Graph(nx.parse_gml(gml.splitlines())))
    graph.remove_edges_from(list(nx.selfloop_edges(graph)))
    return graph.subgraph(max(nx.connected_components(graph), key=len)).copy()


def networks():
    """Yield table number, case ID, graph, community attribute and settings."""
    cases = product([5, 10], [10, 20], [(0.6, 0.1), (0.4, 0.2)])
    for seed, (l, k, (p_in, p_out)) in enumerate(cases):
        probs = [[p_in if i == j else p_out for j in range(l)] for i in range(l)]
        graph = nx.stochastic_block_model([k] * l, probs, seed=seed)
        params = dict(blocks=l, block_size=k, p_in=p_in, p_out=p_out, seed=seed)
        yield 4, f"sbm_{seed}", graph, "block", params

    for size, mu in product([20, 40], [0.05, 0.20, 0.50, 0.75]):
        params = dict(n=200, tau1=3, tau2=2, mu=mu, average_degree=10, max_degree=20,
                      min_community=10, max_community=size, seed=0)
        graph = nx.generators.community.LFR_benchmark_graph(**params)
        graph.remove_edges_from(list(nx.selfloop_edges(graph)))
        # Sets representing the same group must compare equal and be hashable.
        for node in graph:
            graph.nodes[node]["community"] = tuple(sorted(graph.nodes[node]["community"]))
        yield 5, f"lfr_{size}_{mu:.2f}", graph, "community", params

    yield 6, "karate", nx.karate_club_graph(), "club", {}
    yield 6, "football", michigan("football"), "value", {}
    yield 6, "primary", school("primary"), "label", {}
    yield 6, "high", school("high"), "label", {}
    yield 6, "polblogs", michigan("polblogs"), "value", {}


if __name__ == "__main__":
    prepare_data()
    for _, name, graph, label, _ in networks():
        groups = {graph.nodes[node][label] for node in graph}
        print(f"{name:16} {len(graph):4} nodes {graph.size():5} edges {len(groups):2} groups")

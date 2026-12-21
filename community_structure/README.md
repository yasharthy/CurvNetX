# Community structure

These experiments measure how well six edge curvatures distinguish edges
within communities from edges between communities. The results cover
eight stochastic block models, eight LFR graphs and five real networks.

[Tables 4–6](#curvature-gaps) · [Figure 10](#figure-10) · [Network statistics](outputs/network_stats.csv) · [Run the experiments](#run-the-experiments)

## Curvature gaps

The curvature gap is the absolute difference between the two group means,
divided by the root mean square of their sample standard deviations.

$$
\Delta\kappa =
\frac{\left|\bar\kappa_{\mathrm{within}} - \bar\kappa_{\mathrm{between}}\right|}
{\sqrt{(s_{\mathrm{within}}^2 + s_{\mathrm{between}}^2)/2}}.
$$

Larger gaps indicate greater separation relative to the variation within
each group. Each edge contributes once to **Within** or **Between**.
All methods use unit weights. The tables show two decimal places and the
CSV files retain the computed values.

### Table 4. Stochastic block models

Each graph has ℓ blocks of k nodes. The probabilities of an edge within
and between blocks are 0.6 and 0.1 for strong communities, and 0.4 and
0.2 for weak communities. The partition uses the `block` attribute.
Seeds run from 0 to 7 in row order. [Table 4 CSV](outputs/table4.csv)

| ℓ | k | Structure | Within | Between | Forman | Ollivier | Sectional | Menger | Haantjes | Resistance |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 10 | Strong | 134 | 107 | 1.90 | 1.69 | 1.15 | 1.50 | 0.01 | 0.19 |
| 5 | 10 | Weak | 96 | 196 | 0.49 | 0.26 | 0.38 | 0.30 | 0.09 | 0.07 |
| 5 | 20 | Strong | 562 | 407 | 2.76 | 2.80 | 2.19 | 2.21 | 0.56 | 0.18 |
| 5 | 20 | Weak | 386 | 826 | 0.44 | 0.36 | 0.39 | 0.34 | 0.09 | 0.04 |
| 10 | 10 | Strong | 242 | 409 | 1.36 | 1.23 | 0.58 | 1.19 | 0.00 | 0.20 |
| 10 | 10 | Weak | 205 | 883 | 0.35 | 0.26 | 0.34 | 0.20 | 0.11 | 0.12 |
| 10 | 20 | Strong | 1094 | 1736 | 2.11 | 2.14 | 1.83 | 1.94 | 0.27 | 0.08 |
| 10 | 20 | Weak | 799 | 3573 | 0.32 | 0.27 | 0.28 | 0.23 | 0.06 | 0.06 |

### Table 5. LFR benchmark

Each Lancichinetti–Fortunato–Radicchi (LFR) graph has 200 nodes and 14
communities. The generator uses seed 0, power-law exponents of 3 for
degree and 2 for community size, target mean and maximum degrees of 10
and 20, and a minimum community size of 10. We remove self-loops and use
the generated community memberships.

**Limit** sets the maximum community size and **μ** controls mixing
between communities. The largest observed groups have 20 and 29 nodes
for limits of 20 and 40, respectively.
[Table 5 CSV](outputs/table5.csv)

| Limit | μ | Within | Between | Forman | Ollivier | Sectional | Menger | Haantjes | Resistance |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 0.05 | 1037 | 79 | 6.22 | 11.14 | 2.74 | 5.06 | 3.00 | 0.29 |
| 20 | 0.20 | 788 | 419 | 2.85 | 3.95 | 1.97 | 2.81 | 2.01 | 0.03 |
| 20 | 0.50 | 370 | 962 | 0.29 | 0.81 | 0.67 | 0.87 | 0.49 | 0.37 |
| 20 | 0.75 | 96 | 1263 | 0.52 | 0.23 | 0.31 | 0.36 | 0.65 | 0.65 |
| 40 | 0.05 | 1040 | 74 | 4.62 | 10.71 | 2.53 | 4.32 | 2.14 | 0.41 |
| 40 | 0.20 | 818 | 418 | 2.47 | 4.29 | 1.93 | 3.05 | 2.06 | 0.02 |
| 40 | 0.50 | 350 | 979 | 0.27 | 0.68 | 0.47 | 0.71 | 0.36 | 0.24 |
| 40 | 0.75 | 92 | 1282 | 0.60 | 0.19 | 0.34 | 0.36 | 0.66 | 0.77 |

### Table 6. Real networks

The five networks use known community labels. For each school, every
contact group contributes one edge between each pair of participants.
Repeated contacts count as a single edge. [Table 6 CSV](outputs/table6.csv)

| Network | Within | Between | Forman | Ollivier | Sectional | Menger | Haantjes | Resistance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Karate Club | 67 | 11 | 0.91 | 0.90 | 0.59 | 0.83 | 0.92 | 0.08 |
| American College Football | 394 | 219 | 2.86 | 2.94 | 2.03 | 3.00 | 2.70 | 0.00 |
| Primary School | 2562 | 5755 | 1.43 | 0.79 | 1.44 | 0.15 | 0.61 | 0.65 |
| High School | 4035 | 1783 | 3.33 | 2.83 | 1.40 | 2.01 | 0.87 | 0.59 |
| Political Blogosphere | 15139 | 1575 | 0.54 | 1.44 | 0.58 | 0.62 | 0.50 | 0.13 |

| Network | Nodes | Edges | Groups | Partition and preprocessing |
| --- | ---: | ---: | ---: | --- |
| Karate Club | 34 | 78 | 2 | NetworkX `karate_club_graph()`, split by `club` |
| American College Football | 115 | 613 | 12 | Fall 2000 games, conference label `value` |
| Primary School | 242 | 8,317 | 11 | Class labels and projected contact groups |
| High School | 327 | 5,818 | 9 | Class labels and projected contact groups |
| Political Blogosphere | 1,222 | 16,714 | 2 | Political affiliation (`value`) in the largest connected component after merging reciprocal and parallel links and removing self-loops |

## Figure 10

The American College Football network contains 115 teams in 12 conferences.
Node colors identify conferences. Edge colors range from red (low curvature)
to blue (high curvature), with a separate scale for each method.

| (a) Forman | (b) Ollivier | (c) Sectional |
| :---: | :---: | :---: |
| ![Forman network](outputs/figure10/outputs_football_forman.svg) | ![Ollivier network](outputs/figure10/outputs_football_ollivier.svg) | ![Sectional network](outputs/figure10/outputs_football_sectional.svg) |
| ![Forman gap 2.86](outputs/figure10/football_hist_forman.svg) | ![Ollivier gap 2.94](outputs/figure10/football_hist_ollivier.svg) | ![Sectional gap 2.03](outputs/figure10/football_hist_sectional.svg) |
| **(d) Menger** | **(e) Haantjes** | **(f) Resistance** |
| ![Menger network](outputs/figure10/outputs_football_menger.svg) | ![Haantjes network](outputs/figure10/outputs_football_haantjes.svg) | ![Resistance network](outputs/figure10/outputs_football_resistance.svg) |
| ![Menger gap 3.00](outputs/figure10/football_hist_menger.svg) | ![Haantjes gap 2.70](outputs/figure10/football_hist_haantjes.svg) | ![Resistance gap 0.00](outputs/figure10/football_hist_resistance.svg) |

The histograms compare 394 games within conferences (blue) and 219 games
between conferences (red). Each pair of distributions shares 15 equal-width
bins. The curves are Gaussian kernel density estimates with SciPy’s default
bandwidth, evaluated at 300 points and scaled by group size and bin width.
The resistance gap is approximately 0.004305, which rounds to 0.00.

## Run the experiments

After [setup](../README.md#setup), including the Forman build, run the
commands from the repository root. Use the supplied environment with
NetworkX 3.1. Other versions can generate different stochastic block
models from the same seeds.

The first run downloads and verifies six input files in
`community_structure/data/`. See [data credits and terms](#data-credits-and-terms)
for the sources and conditions of use. To download the inputs and list
the networks without computing curvature, run `python community_structure/networks.py`.

**Preview.** Compute the first block model, the disconnected LFR graph,
Karate Club and the complete football dataset. This reproduces all six
panels of Figure 10 in `community_structure/outputs/preview/` without
changing the saved results.

```sh
python community_structure/run_tables.py --preview
python community_structure/figure10.py --preview
```

**Full run.** Compute all 21 networks and replace the saved results in
`community_structure/outputs/`. This can take several hours. The scripts
write each row as it finishes. Complete Tables 4, 5 and 6 have 8, 8 and
5 rows, respectively.

```sh
python community_structure/run_tables.py
python community_structure/figure10.py
```

[Run settings](outputs/settings.json) record software versions, seeds,
parameters, input checksums and graph hashes. [Network statistics](outputs/network_stats.csv)
cover all 21 graphs in either mode, including degrees, component counts,
community sizes and the ratio of within-community to between-community
edge densities.

### Export a single panel

The plotting script reads the local `football_edges.csv` produced by
`run_tables.py` and checks each gap against Table 6. After the preview,
this command exports just the Menger network and histogram.

```sh
python community_structure/figure10.py --preview --method menger
```

Use any [edge method name](../README.md#methods) with `--method`.
Omit `--preview` to use locally computed full results. The
[figure directory](outputs/figure10/) contains a network SVG and
a histogram SVG for each method. Each run also creates interactive HTML
views that load Plotly.js from a CDN. If automatic network export stalls,
add `--manual-svg` and use the HTML view’s camera button to save the SVG.

## Calculation details

- Forman includes triangular faces. Ollivier uses idleness 0.5, uniform
  neighbor mass, unit lengths and the ECOS solver.
- Sectional curvature averages over third vertices in the edge’s connected
  component. For an unweighted edge the score is 2 if the third vertex is
  equidistant from the endpoints and 1 otherwise. Counting ties avoids
  storing all triples.
- Menger contributes √3 per triangle. Haantjes sums √(ℓ − 1) over simple
  paths of up to four edges between the endpoints, where ℓ is path length.
- Resistance uses `weight=None` on each connected component, including
  graphs with stored weights. The LFR case with limit 40 and μ = 0.05
  pools 38 and 1,076 edges from its two components before computing one gap.

The gap uses sample variances (`ddof=1`) with equal weight for each group.
Ollivier and Haantjes edge values have six decimal places. Bakry–Émery
curvature applies only to nodes and does not enter the comparison.

## Data credits and terms

- [NetworkX](https://networkx.org/) supplies the generators for
  [SBM](https://doi.org/10.1016/0378-8733%2883%2990021-7),
  [LFR](https://doi.org/10.1103/PhysRevE.78.046110) and
  [Zachary’s Karate Club](https://doi.org/10.1086/jar.33.4.3629752).
- [Newman’s collection](https://websites.umich.edu/~mejn/netdata/) provides
  [football](https://websites.umich.edu/~mejn/netdata/football.zip)
  ([Girvan and Newman](https://doi.org/10.1073/pnas.122653799)) and
  [political blogs](https://websites.umich.edu/~mejn/netdata/polblogs.zip)
  ([Adamic and Glance](https://doi.org/10.1145/1134271.1134277)).
- The [class-labelled hypergraphs](https://github.com/PhilChodrow/HypergraphModularity/tree/f43f6ed7cbe4f774dc9aeccb903547de40475d8b/data)
  come from [Chodrow et al.](https://doi.org/10.1126/sciadv.abh1303).
  Credit [SocioPatterns](https://sociopatterns.org/) for the
  [primary school](https://sociopatterns.org/datasets/primary-school-temporal-network-data/)
  ([Stehlé et al.](https://doi.org/10.1371/journal.pone.0023176),
  [Gemmetto et al.](https://doi.org/10.1186/s12879-014-0695-9)) and
  [high school](https://sociopatterns.org/datasets/high-school-contact-and-friendship-networks/)
  ([Mastrandrea et al.](https://doi.org/10.1371/journal.pone.0136497))
  data. The underlying data carry
  [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).
  Respect the noncommercial restriction, credit the sources, identify
  changes and apply share-alike terms to distributed adaptations.

Downloaded inputs, annotated football edges and interactive HTML files
stay local. See also the [code notices](../THIRD_PARTY_NOTICES.md).

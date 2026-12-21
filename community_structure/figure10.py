"""Export the individual football networks and histograms for Figure 10."""

import argparse
import csv
import json
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
from plotly.colors import sample_colorscale
from scipy.stats import gaussian_kde

from networks import michigan
from run_tables import METHODS, OUTPUT, curvature_gap, graph_digest


BLUE, RED = "#3b4cc0", "#b40426"
SCALE = [[0, RED], [0.25, "#f9988e"], [0.5, "#f7f7f7"], [0.75, "#6687ed"], [1, BLUE]]
TEAMS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b",
         "#e377c2", "#7f7f7f", "#bcbd22", "#17becf", "#a55194", "#393b79"]


def conference_layout(graph):
    groups = defaultdict(list)
    for team, conference in graph.nodes(data="value"):
        groups[conference].append(team)
    largest = max(map(len, groups.values()))
    positions = {}
    for i, group in enumerate(sorted(groups)):
        angle = 2 * np.pi * i / len(groups)
        center = 6.5 * np.array([np.cos(angle), np.sin(angle)])
        members = groups[group]
        radius = 1.5 * (len(members) / largest)
        for j, team in enumerate(members):
            theta = 2 * np.pi * j / len(members)
            positions[team] = center + radius * np.array([np.cos(theta), np.sin(theta)])
    return positions, groups


def network_plot(pairs, positions, groups, values):
    low, high = values.min(), values.max()
    middle = (low + high) / 2
    colors = sample_colorscale(SCALE, ((values - low) / (high - low)).tolist())
    traces = []
    # Preserve the notebook's drawing order, with thicker links on top.
    for mask, width in [(values <= middle, 1.5), (values > middle, 3.0)]:
        for i in np.flatnonzero(mask):
            u, v = pairs[i]
            x, y = zip(positions[u], positions[v])
            traces.append(go.Scatter(
                x=x, y=y, mode="lines", line=dict(width=width, color=colors[i]),
                text=[f"{u}-{v}: {values[i]:.3f}"] * 2, hoverinfo="text", showlegend=False,
            ))

    ticks = [low, middle, high]
    colorbar = dict(
        len=0.20, thickness=30, outlinewidth=4,
        tickvals=ticks, ticktext=[f"<b>{v:.1f}</b>" for v in ticks],
        tickfont=dict(size=33, weight="bold"),
        x=0.05, y=0.04, xanchor="left", yanchor="bottom",
    )
    traces.append(go.Scatter(
        x=[None], y=[None], mode="markers", hoverinfo="none", showlegend=False,
        marker=dict(size=0, color=[low, high], colorscale=SCALE, cmin=low,
                    cmax=high, showscale=True, colorbar=colorbar),
    ))
    for i, group in enumerate(sorted(groups)):
        teams = groups[group]
        x, y = zip(*(positions[n] for n in teams))
        traces.append(go.Scatter(
            x=x, y=y, mode="markers", text=teams, hoverinfo="text", showlegend=False,
            marker=dict(size=24, color=TEAMS[i], line=dict(width=4, color="black")),
        ))

    fig = go.Figure(traces)
    fig.update_layout(
        width=1000, height=1000, showlegend=False, plot_bgcolor="white",
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(visible=False, constrain="domain"),
        yaxis=dict(visible=False, scaleanchor="x", scaleratio=1),
    )
    return fig


def histogram(values, within, method, gap, output):
    fig, ax = plt.subplots(figsize=(5.3, 3), dpi=100)
    ax.tick_params(axis="both", which="major", labelsize=12)
    ax.spines[["right", "top"]].set_visible(False)
    bins = np.linspace(values.min(), values.max(), 16)
    x = np.linspace(bins[0], bins[-1], 300)
    for mask, color in [(within, BLUE), (~within, RED)]:
        group = values[mask]
        ax.hist(group, bins=bins, color=color, alpha=0.25, edgecolor="black", linewidth=0)
        density = gaussian_kde(group)(x)
        ax.plot(x, density * len(group) * (bins[1] - bins[0]), color=color, lw=3.5)
    ax.text(0.5, 1.1, rf"$\Delta \kappa = {gap:.2f}$", transform=ax.transAxes,
            ha="center", va="top", fontsize=22, weight="bold")
    ax.set_xlabel(f"{method.title()} Curvature", fontsize=18)
    ax.set_ylabel("Frequency", fontsize=16)
    ax.grid(False)
    fig.tight_layout()
    fig.savefig(output, format="svg", metadata={"Date": None})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Use the preview tables")
    parser.add_argument("--method", choices=METHODS, help="Export a single curvature (default: all six)")
    parser.add_argument("--manual-svg", action="store_true",
                        help="Export network SVGs manually from the HTML toolbar instead of using Kaleido")
    args = parser.parse_args()
    out = OUTPUT / "preview" if args.preview else OUTPUT
    graph = michigan("football")
    settings = json.loads((out / "settings.json").read_text(encoding="utf-8"))
    if graph_digest(graph, "value") != settings["cases"]["football"]["graph_sha256"]:
        raise ValueError("Football input differs from the table run")
    with (out / "table6.csv").open(encoding="utf-8") as f:
        football = next(row for row in csv.DictReader(f) if row["network"] == "football")
    with (out / "football_edges.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    pairs = [(row["u"], row["v"]) for row in rows]
    if pairs != list(graph.edges):
        raise ValueError("Football edge list differs from the input graph")
    within = np.array([graph.nodes[u]["value"] == graph.nodes[v]["value"] for u, v in pairs])
    positions, groups = conference_layout(graph)
    folder = out / "figure10"
    folder.mkdir(exist_ok=True)
    for method in ([args.method] if args.method else METHODS):
        values = np.array([float(row[method]) for row in rows])
        gap = curvature_gap(values[within], values[~within])
        if not np.isclose(gap, float(football[method]), atol=1e-12, rtol=0):
            raise ValueError(f"Football edges and Table 6 disagree for {method}")
        histogram(values, within, method, gap, folder / f"football_hist_{method}.svg")
        fig = network_plot(pairs, positions, groups, values)
        filename = f"outputs_football_{method}"
        export = dict(format="svg", width=1000, height=1000, scale=1)
        fig.write_html(folder / f"football_{method}.html", include_plotlyjs="cdn",
                       config={"toImageButtonOptions": dict(filename=filename, **export)})
        if not args.manual_svg:
            fig.write_image(folder / f"{filename}.svg", **export)
        print(f"{method}: gap {gap:.2f}", flush=True)


if __name__ == "__main__":
    main()

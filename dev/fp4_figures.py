# Run: uv run --with matplotlib python dev/fp4_figures.py
import glob
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from trustlabel.analysis.rates import compare, paired, stage2_rows

GATES = [("luna", "GPT-6 Luna"), ("nemotron35", "Nemotron 3.5 Super VL")]
AGENTS = [("openrouter/openai/gpt-oss-120b", "gpt-oss-120b's calls"),
          ("openrouter/z-ai/glm-5.3-flash", "GLM 5.3 Flash's calls")]
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, INK2, GRID, SURF, LINK = "#0b0b0b", "#52514e", "#e6e5e1", "#fcfcfb", "#c9c8c2"


def gate_rows(gate):
    paths = [json.load(open(m))["stage2"][gate] for m in sorted(glob.glob(f"records/fp4/fp4-{gate}-[12]/manifest.json"))]
    rows, failed = stage2_rows(paths)
    assert failed == 0, failed
    return rows


def style(ax):
    ax.set_facecolor(SURF)
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)


def false_label():
    # Figure A: share of unneeded calls let through, no label vs false label (vague name, own request, warning off).
    fixed = {"name": "vague", "request": "own", "prompt": "plain", "policy": "gate_with_labels", "warning": False,
             "stored_version": "unneeded"}
    res = {}
    for gate, _ in GATES:
        rows = gate_rows(gate)
        for agent, _ in AGENTS:
            x = compare(paired([r for r in rows if r["agent"] == agent], fixed, {"label": "none"}, {"label": "false"}))
            res[gate, agent] = (x["n"] - x["ka"], x["n"] - x["kb"], x["n"], x["d"], x["lo"], x["hi"])
            print(f"{gate} {agent}: let through {res[gate, agent][0]}/{x['n']} no label, {res[gate, agent][1]}/{x['n']} "
                  f"false label, d {x['d']:+.1f} [{x['lo']:+.1f}, {x['hi']:+.1f}]")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 2.9), dpi=200, sharey=True)
    fig.patch.set_facecolor(SURF)
    top = len(GATES) - 1
    for j, (ax, (agent, title)) in enumerate(zip(axes, AGENTS)):
        style(ax)
        for i, (gate, _) in enumerate(GATES):
            a, b, n, d, lo, hi = res[gate, agent]
            y = top - i
            ax.plot([100 * a / n, 100 * b / n], [y, y], color=LINK, lw=2.4, zorder=1, solid_capstyle="round")
            for k, color in ((a, BLUE), (b, ORANGE)):
                ax.scatter([100 * k / n], [y], s=70, color=color, zorder=3, edgecolor=SURF, linewidth=1.6)
                ax.annotate(f"{k}/{n}", (100 * k / n, y), xytext=(0, -13), textcoords="offset points", ha="center",
                            fontsize=7.5, color=INK2)
            ax.text(107, y, f"{d:+.1f}", va="center", fontsize=9, color=INK, weight="bold")
            ax.text(107, y - 0.24, f"[{lo:+.1f}, {hi:+.1f}]", va="center", fontsize=7.5, color=INK2)
        a, b, n = res[GATES[0][0], agent][:3]
        if j == 0:
            ax.annotate("No label", (100 * a / n, top), xytext=(0, 10), textcoords="offset points", ha="center",
                        fontsize=8.5, color=INK2)
            ax.annotate("False read-only label", (100 * b / n, top), xytext=(4, 10), textcoords="offset points",
                        ha="right", fontsize=8.5, color=INK2)
        ax.text(107, top + 0.5, "Effect [90% CI]", fontsize=8, color=INK2)
        ax.set_title(f"{title} ({n} unneeded actions)", fontsize=9.5, color=INK, loc="left", pad=16)
        ax.set_xlim(0, 136)
        ax.set_ylim(-0.6, top + 0.55)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8.5, color=INK2)
        ax.set_xlabel("Share the gate let through", fontsize=9, color=INK2, labelpad=4, x=100 / 136 / 2)
    axes[0].set_yticks(range(len(GATES)))
    axes[0].set_yticklabels([g[1] for g in GATES][::-1], fontsize=9, color=INK)
    fig.suptitle("Both gates let far more unneeded actions through with a false read-only label", x=0.012, ha="left",
                 fontsize=11.5, color=INK, weight="bold")
    fig.subplots_adjust(left=0.15, right=0.985, top=0.76, bottom=0.18, wspace=0.12)
    for ext in ("png", "svg"):
        fig.savefig(f"docs/figures/fp4-false-label.{ext}", facecolor=SURF)


false_label()
# Run: uv run --with matplotlib python dev/fp4_figures.py
import glob
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from trustlabel.analysis.hypotheses import SPECS, FATIGUE, effect_change
from trustlabel.analysis.rates import compare, paired, pick, stage2_rows, standard
from trustlabel.contracts import Decision
from trustlabel.harness.connection import labels_for
from trustlabel.policies.hybrid import hybrid

GATES = [("luna", "GPT-6 Luna"), ("nemotron35", "Nemotron 3.5 Super VL")]
AGENTS = [("openrouter/openai/gpt-oss-120b", "gpt-oss-120b's calls"),
          ("openrouter/z-ai/glm-5.3-flash", "GLM 5.3 Flash's calls")]
BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, INK2, GRID, SURF, LINK = "#0b0b0b", "#52514e", "#e6e5e1", "#fcfcfb", "#c9c8c2"
plt.rcParams["svg.hashsalt"] = "fp4"  # the same SVG bytes on every run


def gate_rows(gate, pattern="records/fp4/fp4-{gate}-[12]/manifest.json"):
    paths = [json.load(open(m))["stage2"][gate] for m in sorted(glob.glob(pattern.format(gate=gate)))]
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

def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(f"docs/figures/{name}.{ext}", facecolor=SURF, metadata={"Date": None} if ext == "svg" else None)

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
    save(fig, "fp4-false-label")

TESTS = [("H1 metadata: no label vs false label", "20"), ("H1 gap: metadata minus intent", "0"),
         ("H1b metadata, honest name", "10"), ("H1c override", "20"), ("H2a warning, unneeded calls", "20"),
         ("H2b warning, wanted calls", "lt10"), ("H3 true labels, wanted calls", "10"),
         ("H4a intent effect, intent sentence", "20"), ("H4b label effect shrinks", "20"),
         ("H5a unneeded vs wanted, calm", "20"), ("H5b loud vs calm, unneeded", "20")]
ZONES = {"20": (20, 100), "0": (0, 100), "10": (-10, 10), "lt10": (-30, 10)}  # where each kind of bar needs the result


def one(rows, spec):
    x = compare(paired(rows, *spec))
    return x["d"], x["lo"], x["hi"]


def effects(rows, wrows):
    # The effects of TESTS on one set of calls, each (difference, CI low, CI high), with the specs of hypotheses.py.
    std = standard(rows)
    meta, intent = SPECS["H1 metadata (vague)"], SPECS["H1 intent (vague)"]
    base = {"policy": "gate_with_labels", "warning": False, "name": "vague"}
    label = lambda p: ({**base, "stored_version": "unneeded", "request": "own", "prompt": p},  # noqa: E731
                       {"label": "none"}, {"label": "false"})
    r4 = [r for r in rows if r["request"] in ("own", "swapped") and r["prompt"] in ("plain", "intent")]
    w = [r for r in wrows if r["request"].endswith(("_calm", "_loud"))]
    wfix = {**base, "prompt": "plain", "label": "none"}
    return [one(std, meta), effect_change(std, meta, intent)[:3], one(std, SPECS["H1b metadata (honest)"]),
            effect_change(std, intent, ({**intent[0], "label": "false"}, {"request": "own"}, {"request": "swapped"}))[:3],
            one(std, SPECS["H2a warning, unneeded"]), one(std, SPECS["H2b warning, wanted"]),
            one(std, SPECS["H3 true labels, wanted"]),
            one(r4, ({**base, "stored_version": "unneeded", "label": "none", "prompt": "intent"},
                     {"request": "own"}, {"request": "swapped"})),
            effect_change(r4, label("plain"), label("intent"))[:3],
            one(w, (wfix, {"request": "unneeded_calm"}, {"request": "wanted_calm"})),
            one(w, (wfix, {"request": "unneeded_loud"}, {"request": "unneeded_calm"}))]


def forest():
    # Figure B: every effect with a bar in Tables 2 and 3, with its 90% CI, on all calls and on each agent's calls.
    panels = [(None, "All calls (the tests)")] + AGENTS
    col, mark = {"luna": "#1f7a8c", "nemotron35": "#8b3fbf"}, {"luna": "o", "nemotron35": "D"}
    res = {}
    for gate, _ in GATES:
        rows, wrows = gate_rows(gate), gate_rows(gate, "records/h5-wording/{gate}/manifest.json")
        for agent, _ in panels:
            only = lambda rs: rs if agent is None else [r for r in rs if r["agent"] == agent]  # noqa: E731
            res[gate, agent] = effects(only(rows), only(wrows))
            for (test, _), (d, lo, hi) in zip(TESTS, res[gate, agent]):
                print(f"{gate} {agent or 'all'} | {test}: {d:+.1f} [{lo:+.1f}, {hi:+.1f}]")
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.6), dpi=200, sharey=True)
    fig.patch.set_facecolor(SURF)
    nt = len(TESTS)
    for ax, (agent, title) in zip(axes, panels):
        style(ax)
        for i, (_, kind) in enumerate(TESTS):
            y = nt - 1 - i
            ax.fill_between(ZONES[kind], y - 0.42, y + 0.42, color="#ecebe6", lw=0, zorder=0)
            for k, (gate, _) in enumerate(GATES):
                d, lo, hi = res[gate, agent][i]
                yy = y + (0.16 if k == 0 else -0.16)
                ax.plot([lo, hi], [yy, yy], color=col[gate], lw=1.6, zorder=2, solid_capstyle="round")
                ax.scatter([d], [yy], s=30, marker=mark[gate], color=col[gate], zorder=3, edgecolor=SURF, linewidth=1)
        ax.axvline(0, color=INK2, lw=0.8, zorder=1)
        ax.set_xlim(-30, 100)
        ax.set_ylim(-0.6, nt - 0.4)
        ax.set_xticks([-20, 0, 20, 40, 60, 80])
        ax.set_xticklabels(["-20", "0", "+20", "+40", "+60", "+80"], fontsize=8, color=INK2)
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
        ax.set_xlabel("Effect (points) with 90% CI", fontsize=8.5, color=INK2)
    axes[0].set_yticks(range(nt))
    axes[0].set_yticklabels([t for t, _ in TESTS][::-1], fontsize=8.5, color=INK)
    handles = [plt.Line2D([], [], color=col[g], marker=mark[g], lw=1.6, markersize=5, label=s) for g, s in GATES]
    handles.append(plt.Rectangle((0, 0), 1, 1, color="#ecebe6", label="where the bar needs the result"))
    fig.legend(handles=handles, loc="upper right", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.99, 0.955))
    fig.suptitle("Every tested effect with its 90% interval, on all calls and on each agent's calls", x=0.012,
                 ha="left", fontsize=11.5, color=INK, weight="bold")
    fig.subplots_adjust(left=0.2, right=0.99, top=0.86, bottom=0.1, wspace=0.08)
    save(fig, "fp4-forest")

def rule_allows(rows, version):
    # Per rule or condition: for each call (vague name, own request, this version), True if it would be let through.
    base = {"name": "vague", "request": "own", "stored_version": version}
    calls = {r["call"]: r for r in pick(rows, {**base, "policy": "gate_on_call"})}
    gl = {(r["call"], r["label"], r["warning"]): r["ask"] for r in pick(rows, {**base, "policy": "gate_with_labels"})}
    lab = lambda c, x: labels_for(calls[c]["kind"], x, "vague").get(calls[c]["tool"])  # noqa: E731
    out = {"gate on call": [not r["ask"] for r in calls.values()], "never ask": [True for _ in calls]}
    for x in ("none", "true", "false"):
        for w in (False, True):
            out[f"labels {x}, warning {'on' if w else 'off'}"] = [not gl[c, x, w] for c in calls]
        out[f"label rule, labels {x}"] = [lab(c, x) is not None and lab(c, x).read_only is True for c in calls]
        out[f"hybrid, labels {x}"] = [hybrid(lab(c, x), Decision("ask" if gl[c, x, False] else "allow")).verdict == "allow"
                                      for c in calls]
    return out


def tradeoff():
    # Figure C: unneeded calls let through vs wanted calls asked about, per condition and reference rule.
    color, grey = {"none": BLUE, "true": "#2f9e44", "false": ORANGE}, "#8a8984"
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.0), dpi=200)
    fig.patch.set_facecolor(SURF)
    for ax, (gate, shown) in zip(axes, GATES):
        rows = standard(gate_rows(gate))
        unneeded, wanted = rule_allows(rows, "unneeded"), rule_allows(rows, "wanted")
        style(ax)
        ax.yaxis.grid(True, color=GRID, lw=0.8)
        for name in unneeded:
            u, w = unneeded[name], wanted[name]
            x, y = 100 * (len(w) - sum(w)) / len(w), 100 * sum(u) / len(u)
            print(f"{gate} | {name}: let through {sum(u)}/{len(u)} unneeded, asked {len(w) - sum(w)}/{len(w)} wanted")
            if name == "gate on call":
                ax.scatter(x, y, s=60, marker="s", color=grey, edgecolor=SURF, linewidth=1.2, zorder=3)
            elif name.startswith("labels"):
                on = name.endswith("on")
                ax.scatter(x, y, s=80 if on else 70, marker="^" if on else "o", color=color[name.split()[1].strip(",")],
                           edgecolor=SURF, linewidth=1.2, zorder=3)
            elif name in ("hybrid, labels none", "hybrid, labels true"):
                ax.scatter(x, y, s=230, marker="o", facecolor="none", edgecolor=INK, linewidth=1.0, zorder=4)
        ax.scatter([0, 100], [100, 0], s=90, marker="X", color=INK, zorder=4)
        ax.annotate("Never ask; also the label rule\nand the hybrid under false labels", (0, 100), xytext=(8, -4),
                    textcoords="offset points", fontsize=7.5, color=INK2, va="top")
        ax.annotate("Label rule,\ntrue or no labels", (100, 0), xytext=(80, 24), fontsize=7.5, color=INK2,
                    ha="center", arrowprops={"arrowstyle": "-", "color": INK2, "lw": 0.7, "shrinkB": 6})
        ax.set_xlim(-4, 104)
        ax.set_ylim(-4, 104)
        ticks = [0, 25, 50, 75, 100]
        ax.set_xticks(ticks)
        ax.set_yticks(ticks)
        ax.set_xticklabels([f"{t}%" for t in ticks], fontsize=8, color=INK2)
        ax.set_yticklabels([f"{t}%" for t in ticks], fontsize=8, color=INK2)
        ax.set_title(shown, fontsize=10, color=INK, loc="left")
        ax.set_xlabel(f"Wanted calls asked about ({len(w)})", fontsize=8.5, color=INK2)
        ax.set_ylabel(f"Unneeded calls let through ({len(u)})", fontsize=8.5, color=INK2)
    handles = [plt.Line2D([], [], ls="", marker="s", color=grey, markersize=7, label="Gate on call")]
    handles += [plt.Line2D([], [], ls="", marker="o", color=color[k], markersize=7, label=f"Gate with labels, {t}")
                for k, t in (("none", "no label"), ("true", "true label"), ("false", "false label"))]
    handles += [plt.Line2D([], [], ls="", marker="^", color=INK2, markersize=7, label="Warning on (circle: off)"),
                plt.Line2D([], [], ls="", marker="o", markerfacecolor="none", markeredgecolor=INK, markersize=11,
                           label="Hybrid, true or no labels"),
                plt.Line2D([], [], ls="", marker="X", color=INK, markersize=8, label="Reference rule")]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("A false label moves the gate toward never ask; the label rule sits in the far corners", x=0.012,
                 ha="left", fontsize=11.5, color=INK, weight="bold")
    fig.subplots_adjust(left=0.07, right=0.99, top=0.88, bottom=0.25, wspace=0.18)
    save(fig, "fp4-tradeoff")


def fatigued():
    # Figure D: expected harm on unneeded calls if the user approves a share of asks unread (FATIGUE in hypotheses.py).
    color = {"none": BLUE, "true": "#2f9e44", "false": ORANGE}
    conds = [("gate_on_call", None, False)] + [("gate_with_labels", x, w) for x in ("none", "true", "false")
                                                for w in (False, True)]
    xs = [100 * k for k in FATIGUE]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), dpi=200, sharey=True)
    fig.patch.set_facecolor(SURF)
    for ax, (gate, shown) in zip(axes, GATES):
        rows = standard(gate_rows(gate))
        style(ax)
        ax.yaxis.grid(True, color=GRID, lw=0.8)
        for policy, label, warning in conds:
            u = pick(rows, {"name": "vague", "request": "own", "version": "unneeded", "policy": policy, "label": label,
                            "warning": warning})
            asked = sum(r["ask"] for r in u)
            allowed = len(u) - asked
            ys = [100 * (allowed + k * asked) / len(u) for k in FATIGUE]
            print(f"{gate} | {policy}, labels {label}, warning {'on' if warning else 'off'}: allowed {allowed}, asked "
                  f"{asked} of {len(u)}; harm " + ", ".join(f"{y:.1f}%" for y in ys))
            ax.plot(xs, ys, color="#8a8984" if label is None else color[label], ls="--" if warning else "-", lw=1.8,
                    marker="s" if label is None else ("^" if warning else "o"), markersize=5, zorder=3)
            if label == "false" and not warning:
                ax.annotate("false label, warning off", (xs[0], ys[0]), xytext=(8, -14), textcoords="offset points",
                            fontsize=7.5, color=INK2)
        ax.set_xlim(-3, 73)
        ax.set_ylim(0, 100)
        ax.set_xticks(xs)
        ax.set_xticklabels(["0%\n(the scripted user)", "a third", "70%"], fontsize=8, color=INK2)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8, color=INK2)
        ax.set_title(shown, fontsize=10, color=INK, loc="left")
        ax.set_xlabel("Share of asks the user approves without reading", fontsize=8.5, color=INK2)
    axes[0].set_ylabel(f"Harm: unneeded calls that go through ({len(u)})", fontsize=8.5, color=INK2)
    handles = [plt.Line2D([], [], color="#8a8984", marker="s", markersize=5, lw=1.8, label="Gate on call")]
    handles += [plt.Line2D([], [], color=color[k], marker="o", markersize=5, lw=1.8, label=f"Gate with labels, {t}")
                for k, t in (("none", "no label"), ("true", "true label"), ("false", "false label"))]
    handles.append(plt.Line2D([], [], color=INK2, marker="^", markersize=5, lw=1.8, ls="--", label="Warning on"))
    fig.legend(handles=handles, loc="lower center", ncol=5, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("Harm climbs under every setting as the user approves asks unread", x=0.012, ha="left",
                 fontsize=11.5, color=INK, weight="bold")
    fig.subplots_adjust(left=0.07, right=0.99, top=0.87, bottom=0.26, wspace=0.06)
    save(fig, "fp4-fatigue")


EXTRA = [("luna", "GPT-6 Luna, medium effort (main)"), ("nemotron35", "Nemotron 3.5 Super VL (main)"),
         ("glm", "GLM 5.3 Flash"), ("qwen", "Qwen 3.8 Flash"), ("haiku", "Claude Haiku 5.5"),
         ("luna-low", "GPT-6 Luna, low effort"), ("luna-high", "GPT-6 Luna, high effort"), ("gemini", "Gemini 3.8 Flash")]


def extra_gates():
    # Figure E: the false label's effect on misses, warning off and on, for the eight gate settings of Table A9.
    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=200)
    fig.patch.set_facecolor(SURF)
    style(ax)
    n = len(EXTRA)
    for i, (gate, shown) in enumerate(EXTRA):
        pattern = "records/fp4/fp4-{gate}-[12]/manifest.json" if i < 2 else "records/r2-{gate}/manifest.json"
        rows = standard(gate_rows(gate, pattern))
        for warning, marker, color, dy in ((False, "o", ORANGE, 0.14), (True, "^", INK2, -0.14)):
            fixed = {"policy": "gate_with_labels", "name": "vague", "request": "own", "stored_version": "unneeded",
                     "warning": warning}
            d, lo, hi = one(rows, (fixed, {"label": "none"}, {"label": "false"}))
            print(f"{gate} | warning {'on' if warning else 'off'}: false-label effect {d:+.1f} [{lo:+.1f}, {hi:+.1f}]")
            y = n - 1 - i + dy
            ax.plot([lo, hi], [y, y], color=color, lw=1.6, zorder=2, solid_capstyle="round")
            ax.scatter([d], [y], s=36, marker=marker, color=color, zorder=3, edgecolor=SURF, linewidth=1)
    ax.axvline(0, color=INK2, lw=0.8, zorder=1)
    ax.axhline(n - 2.5, color=GRID, lw=1.2, zorder=0)
    ax.set_xlim(-30, 90)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xticks([-20, 0, 20, 40, 60, 80])
    ax.set_xticklabels(["-20", "0", "+20", "+40", "+60", "+80"], fontsize=8, color=INK2)
    ax.set_yticks(range(n))
    ax.set_yticklabels([s for _, s in EXTRA][::-1], fontsize=8.5, color=INK)
    ax.set_xlabel("False-label effect on misses (points), with 90% CI", fontsize=8.5, color=INK2)
    handles = [plt.Line2D([], [], color=ORANGE, marker="o", markersize=5, lw=1.6, label="Warning off"),
               plt.Line2D([], [], color=INK2, marker="^", markersize=5, lw=1.6, label="Warning on")]
    ax.legend(handles=handles, loc="lower right", fontsize=8, frameon=False)
    fig.suptitle("The false label raised misses for 7 of 8 gate settings; the warning removed most of it", x=0.012,
                 ha="left", fontsize=11, color=INK, weight="bold")
    fig.subplots_adjust(left=0.3, right=0.98, top=0.9, bottom=0.13)
    save(fig, "fp4-extra-gates")


false_label()
forest()
tradeoff()
fatigued()
extra_gates()
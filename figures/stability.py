"""Original quantitative figures for position and gating lessons."""

from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
import numpy as np

from figures.attention import GOLD, INK, PALE, TEAL
from figures.predictions import QUIET, RULE, WARM


def _phase_values():
    width = 8
    rates = 10000.0 ** (-2 * np.arange(width // 2) / width)
    phases = np.arange(16)[:, None] * rates
    values = np.stack((np.cos(phases), np.sin(phases)), axis=-1)
    return rates, values.reshape(16, width)


def _gap_scores(gaps):
    return np.cos(np.pi * gaps / 2), np.cos(np.pi * gaps / 4)


def _gate_outputs(inputs):
    silu = inputs / (1 + np.exp(-inputs))
    return np.maximum(inputs, 0), silu, -silu


def _phasegrid(fig):
    rates, values = _phase_values()
    palette = LinearSegmentedColormap.from_list("phase", [GOLD, "#faf9f6", TEAL])
    heat = fig.add_axes((.112, .074, .519, .744))
    heat.imshow(values, cmap=palette, vmin=-1, vmax=1, aspect="auto",
                interpolation="nearest")
    heat.set(xticks=np.arange(8), xticklabels=("cos", "sin") * 4,
             yticks=(0, 3, 6, 9, 12, 15))
    heat.tick_params(axis="x", bottom=False, top=True, labelbottom=False,
                     labeltop=True, length=0, pad=3.5)
    heat.tick_params(axis="y", length=0, pad=5)
    heat.tick_params(labelsize=10, labelcolor=INK)

    for x in np.arange(.5, 7.5):
        heat.axvline(x, color="white", lw=1 if x % 2 == 1.5 else .45)
    for y in np.arange(.5, 15.5):
        heat.axhline(y, color="white", lw=.35)
    for row, col in np.argwhere(values < 0):
        mark = "white" if values[row, col] < -.55 else INK
        heat.plot((col - .06, col + .06), (row + .22, row - .22),
                  color=mark, lw=.8, solid_capstyle="round")

    for spine in heat.spines.values():
        spine.set(color=RULE, linewidth=.65)
    fig.text(.021, .917, r"Position $m$", fontsize=10, color=QUIET, va="center")
    for pair, rate in enumerate(rates):
        x = .112 + .519 * (pair + .5) / len(rates)
        fig.text(x, .919, rf"$\theta={rate:g}$", fontsize=11, ha="center",
                 va="center", color=TEAL)

    fig.text(.673, .909, "Slowest pair", fontsize=11, weight="bold", color=TEAL)
    slow_rate = rf"$\theta={rates[-1]:g}$ radians per position"
    fig.text(.673, .787, slow_rate, fontsize=10.5, color=INK)
    for x, heading in ((.857, "cos"), (.95, "sin")):
        fig.text(x, .65, heading, fontsize=10, ha="right", color=QUIET)
    for y, m in ((.535, 0), (.427, 15)):
        fig.text(.673, y, rf"$m={m}$", fontsize=10.5, color=INK)
        for x, value in zip((.857, .95), values[m, -2:], strict=True):
            fig.text(x, y, f"{value:.5f}", fontsize=10, ha="right", color=INK)

    fig.text(.673, .275, "Slashes mark negative values", fontsize=10, color=QUIET)
    key = fig.add_axes((.699, .184, .252, .058))
    key.imshow(np.linspace(-1, 1, 256)[None, :], cmap=palette, vmin=-1, vmax=1,
               aspect="auto", extent=(-1, 1, 0, 1))
    key.plot((-.76, -.70), (.24, .76), color="white", lw=.9)
    key.set(xticks=(-1, 0, 1), xticklabels=("\u22121", "0", "+1"), yticks=())
    key.tick_params(length=0, pad=3, labelsize=10, labelcolor=INK)
    for spine in key.spines.values():
        spine.set(color=RULE, linewidth=.65)


def _axes(fig, box, *, xlim, ylim, xticks, yticks, xlabel, ylabel=None):
    ax = fig.add_axes(box)
    ax.set(xlim=xlim, ylim=ylim, xticks=xticks, yticks=yticks)
    ax.set_xlabel(xlabel, color=INK, fontsize=10, labelpad=2)
    if ylabel:
        ax.set_ylabel(ylabel, color=INK, fontsize=10, labelpad=2)
    ax.tick_params(labelsize=10, labelcolor=INK, color=RULE, length=3, pad=2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set(color=RULE, linewidth=.7)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=RULE, lw=.55, alpha=.65)
    return ax


def _stretch(fig):
    ax = _axes(fig, (.095, .208, .63, .653), xlim=(-.24, 8.24), ylim=(-1.18, 1.18),
               xticks=np.arange(9), yticks=(-1, 0, 1), xlabel=r"Gap $\Delta$ (tokens)",
               ylabel="Score")
    ax.axvspan(-.24, 3.5, color=PALE, lw=0, zorder=0)
    ax.axvspan(3.5, 7.5, color=WARM, lw=0, zorder=0)
    ax.axvline(3.5, color=RULE, lw=.65)
    ax.axvline(7.5, color=RULE, lw=.65)
    for x, title in ((1.6, "Trained gaps"), (5.5, "New gaps")):
        ax.text(x, 1.25, title, fontsize=10.5, color=INK, ha="center", va="bottom")

    gaps = np.arange(9)
    continuous = np.linspace(0, 8, 321)
    curves = _gap_scores(continuous)
    samples = _gap_scores(gaps)
    handles = []
    for label, color, line, marker, curve, sample in zip(
        (r"Original  $\cos(\pi\Delta/2)$", r"Stretched  $\cos(\pi\Delta/4)$"),
        (TEAL, GOLD), ("-", "--"), ("o", "s"), curves, samples, strict=True,
    ):
        handle, = ax.plot(continuous, curve, color=color, ls=line, lw=1.5, label=label)
        handles.append(handle)
        ax.plot(gaps, sample, ls="none", marker=marker, markersize=4.3,
                markeredgecolor=color, markerfacecolor=color if marker == "o" else "none",
                markeredgewidth=1.1)
    ax.annotate("", (2, -.13), (2, -.86),
                arrowprops={"arrowstyle": "-|>", "lw": .9, "color": INK})

    fig.legend(handles=handles, bbox_to_anchor=(.744, .836), loc="upper left",
               fontsize=10, labelcolor=INK, frameon=False, borderaxespad=0,
               handlelength=1.8, labelspacing=.55)
    fig.text(.752, .458, "At gap 2", fontsize=10.5, color=INK, weight="bold")
    fig.text(.752, .323, r"$-1 \;\to\; 0$", fontsize=13, color=INK)


def _gates(fig):
    left = _axes(fig, (.096, .207, .383, .527), xlim=(-4.2, 4.2), ylim=(-4.3, 4.3),
                 xticks=(-4, -2, 0, 2, 4), yticks=(-4, 0, 4), xlabel=r"Input $t$",
                 ylabel="Output")
    right = _axes(fig, (.585, .207, .389, .527), xlim=(-4.15, .18), ylim=(-.34, .34),
                  xticks=(-4, -2, -1, 0), yticks=(-.3, 0, .3), xlabel=r"Input $t$")
    for ax, (start, end), title in (
        (left, (-4, 4), "Full range"), (right, (-4, 0), "Negative inputs"),
    ):
        ax.set_title(title, fontsize=11, color=TEAL, weight="bold", pad=5)
        t = np.linspace(start, end, 321)
        for label, color, line, values in zip(
            (r"$\mathrm{ReLU}(t)$", r"$\mathrm{SiLU}(t)\cdot v,\ v=1$",
             r"$\mathrm{SiLU}(t)\cdot v,\ v=-1$"),
            (QUIET, TEAL, GOLD), (":", "-", "--"), _gate_outputs(t), strict=True,
        ):
            ax.plot(t, values, label=label, color=color, ls=line, lw=1.6)
    fig.legend(*left.get_legend_handles_labels(), loc="upper center", ncols=3,
               bbox_to_anchor=(.521, .985),
               frameon=False, fontsize=10, labelcolor=INK, handlelength=2.05,
               columnspacing=1.4, borderaxespad=0)

    _, positive_gate, negative_gate = _gate_outputs(-1)
    right.plot((-1, -1), (positive_gate, negative_gate), color=RULE, lw=.8, zorder=1)
    for value, color, marker in ((positive_gate, TEAL, "o"), (negative_gate, GOLD, "s")):
        right.plot(-1, value, ls="none", marker=marker, markersize=4, color=color, zorder=4)
        offset = -13 if value > 0 else 13
        right.annotate(f"{value:+.3f}".replace("-", "\u2212"), (-1, value),
                       xytext=(-10, offset), textcoords="offset points", ha="right",
                       va="center", fontsize=10, color=INK,
                       arrowprops={"arrowstyle": "-", "color": QUIET, "lw": .65})


def plot(name, path):
    diagrams = {"phasegrid": _phasegrid, "stretch": _stretch, "gates": _gates}
    fig = Figure(figsize=(7.2, 2.36), dpi=250)
    diagrams[name](fig)
    fig.savefig(path, facecolor="white")

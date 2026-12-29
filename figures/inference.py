"""Original diagrams for grouped, sparse and kernel-approximated attention."""

from matplotlib.colors import ListedColormap
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
import numpy as np

from figures.attention import GOLD, INK, PALE, TEAL
from figures.predictions import QUIET, RULE, WARM
from figures.stability import _axes


def _group_layout(group_count):
    head_count = 4
    group_by_head = np.arange(head_count) // (head_count // group_count)
    cache_scalars = 4 * group_count * (2 + 2)
    return group_by_head, cache_scalars


def _groups(fig):
    head_positions = np.linspace(.13, .87, 4)
    for panel, (title, group_count) in enumerate((
        ("Multi-head", 4), ("Grouped-query", 2), ("Multi-query", 1),
    )):
        routing, cache_size = _group_layout(group_count)
        group_positions = [head_positions[routing == group].mean()
                           for group in range(group_count)]

        ax = fig.add_axes((.097 + .299 * panel, 0, .276, 1))
        ax.set(xlim=(0, 1), ylim=(0, 1))
        ax.axis("off")
        ax.text(.5, .93, title, ha="center", va="center", fontsize=11,
                color=TEAL, weight="bold")
        ax.text(.5, .206, f"{cache_size} cache scalars", ha="center", va="center",
                fontsize=10, color=INK)

        for head_x, group in zip(head_positions, routing, strict=True):
            group_x = group_positions[group]
            port = group_x + .16 * (head_x - group_x)
            ax.annotate("", (port, .465), (head_x, .642),
                        arrowprops={"arrowstyle": "-|>", "lw": .85, "color": QUIET,
                                    "mutation_scale": 8, "shrinkA": 0, "shrinkB": 0})
        for positions, y, face, edge in (
            (head_positions, .706, PALE, TEAL),
            (group_positions, .401, WARM, GOLD),
        ):
            for index, x in enumerate(positions):
                ax.add_patch(Rectangle((x - .082, y - .064), .164, .128,
                                       facecolor=face, edgecolor=edge, lw=.72))
                ax.text(x, y, str(index), ha="center", va="center",
                        fontsize=10, color=INK)

    fig.text(.011, .706, "Query\nheads", fontsize=9.5, color=INK, va="center")
    fig.text(.011, .401, "KV\ngroups", fontsize=9.5, color=INK, va="center")
    fig.text(.535, .066, r"Per layer with $B=1,\ T=4,\ d_k=d_v=2$",
             ha="center", va="center", fontsize=10, color=QUIET)


def _visibility():
    tokens = np.arange(8)
    gap = tokens[:, None] - tokens[None, :]
    causal = gap >= 0
    window = causal & (gap < 3)
    global_key = window | (tokens[None, :] == 0)
    return causal, window, global_key


def _patterns(fig):
    masks = _visibility()
    added = masks[2] & ~masks[1]
    palette = ListedColormap(("#f1f3f1", TEAL, GOLD))
    for panel, (title, visible) in enumerate(zip(
        ("Full causal", "Window of 3", "Window of 3 + key 0"), masks, strict=True,
    )):
        x = .093 + .303 * panel
        width = .247
        ax = fig.add_axes((x, .145, width, .72))
        cells = visible.astype(int)
        if panel == 2:
            cells[added] = 2
        ax.imshow(cells, cmap=palette, vmin=0, vmax=2, interpolation="nearest")
        ax.set(xticks=np.arange(8), yticks=np.arange(8))
        ax.tick_params(length=0, pad=3, labelsize=9, labelcolor=INK,
                       left=False, labelleft=(panel == 0))
        for boundary in np.arange(.5, 7.5):
            ax.axhline(boundary, color="white", lw=.55)
            ax.axvline(boundary, color="white", lw=.55)
        for spine in ax.spines.values():
            spine.set(color=RULE, linewidth=.65)
        if panel == 2:
            rows, columns = np.nonzero(added)
            ax.plot(columns, rows, ls="none", marker="o", ms=2.5,
                    mfc=INK, mec=INK)

        fig.text(x + width / 2, .984, title, ha="center", va="top",
                 fontsize=11, color=TEAL, weight="bold")
        fig.text(x + width / 2, .907, f"{visible.sum()} visible pairs",
                 ha="center", va="center", fontsize=9.5, color=QUIET)

    fig.text(.020, .535, r"Query position $i$", fontsize=10, color=INK,
             rotation=90, ha="center", va="center")
    fig.text(.520, .014, r"Key position $j$", fontsize=10, color=INK,
             ha="center", va="bottom")


def _kernel_reads(queries):
    scores = np.asarray(queries)[..., None] * np.log([1, 2, 4])
    values = np.array([2, 4, 6])
    linear = 1 + scores
    cubic = linear + scores**2 / 2 + scores**3 / 6
    return tuple((weights @ values) / weights.sum(axis=-1)
                 for weights in (np.exp(scores), cubic, linear))


def _kernel(fig):
    ax = _axes(fig, (.104, .207, .609, .630), xlim=(-.035, 2.035),
               ylim=(3.94, 5.55), xticks=(0, .5, 1, 1.5, 2),
               yticks=(4, 4.5, 5, 5.5), xlabel=r"Query $q$",
               ylabel="Normalized read")
    ax.set_xticklabels(("0", "0.5", "1", "1.5", "2"))
    ax.axvline(1, color=QUIET, lw=.8, ls=(0, (2, 3)))
    fig.text(.104, .98, r"Keys $0,\ \ln 2,\ \ln 4$       Values $2,\ 4,\ 6$",
             va="top", fontsize=10, color=INK)

    queries = np.linspace(0, 2, 321)
    at_one = _kernel_reads(1)
    fig.text(.755, .801, r"Read at $q=1$", fontsize=11, weight="bold",
             color=TEAL, va="center")
    key = fig.add_axes((.755, .259, .230, .470))
    key.set(xlim=(0, 1), ylim=(0, 1))
    key.axis("off")
    for label, color, style, read, value, y in zip(
        ("Exact", "Degree 3", "Degree 1"), (TEAL, INK, GOLD),
        ("-", "--", (0, (1, 1.7))), _kernel_reads(queries), at_one,
        (.82, .49, .16), strict=True,
    ):
        ax.plot(queries, read, color=color, ls=style, lw=1.65)
        key.plot((0, .16), (y, y), color=color, ls=style, lw=1.65)
        key.text(.23, y, label, fontsize=10, color=INK, va="center")
        key.text(.99, y, f"{value:.3f}", fontsize=10, color=INK,
                 va="center", ha="right")


def plot(name, path):
    diagrams = {
        "groups": (_groups, 2.02),
        "patterns": (_patterns, 2.48),
        "kernel": (_kernel, 2.36),
    }
    draw, height = diagrams[name]
    fig = Figure(figsize=(7.2, height), dpi=250)
    draw(fig)
    fig.savefig(path, facecolor="white")

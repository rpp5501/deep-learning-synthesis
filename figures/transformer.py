"""Original diagrams for the complete causal decoder."""

from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from figures.attention import GOLD, INK, PALE, TEAL
from figures.predictions import QUIET, RULE, WARM


def _text(ax, x, y, label, size=11, color=INK, *, bold=False, align="center"):
    ax.text(x, y, label, ha=align, va="center", fontsize=size, color=color,
            weight="bold" if bold else "normal")


def _cell(ax, x, y, width, height, fill, *, edge=RULE, hatch=None):
    ax.add_patch(Rectangle((x - width / 2, y - height / 2), width, height,
                           facecolor=fill, edgecolor=edge, linewidth=.7,
                           hatch=hatch))


def _two_reads(ax):
    _text(ax, .11, 2.02, "Query go (second row)", 11, TEAL, bold=True, align="left")
    _text(ax, 7.08, 2.02, r"Values and reads in units of $a=1/\sqrt{1+\epsilon}$",
          10, QUIET, align="right")

    entries = (
        (2.70, "Head 1", (("0", r"$\ln 3$"), ("1/4", "3/4"), ("(1, −1)", "(1, 1)")), "(1, 1/2)"),
        (5.62, "Head 2", (("0", "0"), ("1/2", "1/2"), ("(1, −1)", "(−1, −1)")), "(0, −1)"),
    )
    rows = ((1.29, "Scaled score"), (1.03, "Softmax weight"), (.77, "Value"))
    for y, label in rows:
        _text(ax, .11, y, label, 10.5, QUIET, align="left")
    _text(ax, .11, .50, "Weighted read", 10.5, QUIET, align="left")

    for x, title, values, output in entries:
        _text(ax, x, 1.76, title, 12, TEAL, bold=True)
        for offset, token in ((-.6, "START"), (.6, "go")):
            _text(ax, x + offset, 1.54, token, 10, QUIET)
        for (y, label), (start, go) in zip(rows, values, strict=True):
            for offset, number in ((-.6, start), (.6, go)):
                if label == "Softmax weight":
                    _cell(ax, x + offset, y, 1.08, .22, PALE)
                _text(ax, x + offset, y, number)
        _text(ax, x, .50, output, 11, bold=True)
        ax.annotate("", (x, .295), (x, .395), arrowprops={
            "arrowstyle": "-|>", "color": TEAL, "lw": 1,
            "shrinkA": 0, "shrinkB": 0,
        })

    _cell(ax, 4.16, .155, 4.27, .25, WARM)
    _text(ax, 4.16, .155, "Concatenate   (1, 1/2, 0, −1)", 11, bold=True)


def _offset_mask(ax):
    prefix, chunk = 2, 2
    tokens = ("START", "go", "go", "home")
    for left, title, use_offset in (
        (.07, r"Upper-left mask   $j\leq i$", False),
        (3.73, r"Offset mask   $j\leq P+i$", True),
    ):
        _text(ax, left + 1.63, 1.96, title, 12, TEAL, bold=True)
        _text(ax, left + .45, 1.58, "Query", 10, QUIET)
        _text(ax, left + .45, 1.36, r"$P+i$", 10, QUIET)
        for key, token in enumerate(tokens):
            x = left + 1.19 + .61 * key
            _text(ax, x, 1.58, f"{key}", 10, QUIET)
            _text(ax, x, 1.36, token, 10)
            for local_query in range(chunk):
                query = prefix + local_query
                y = 1.04 - .38 * local_query
                visible = key <= (query if use_offset else local_query)
                missing = not visible and key <= query
                if missing:
                    _cell(ax, x, y, .57, .31, WARM, edge=GOLD, hatch="//")
                    ax.text(x, y, "0", ha="center", va="center", color=INK,
                            fontsize=11, bbox={"facecolor": WARM, "edgecolor": "none", "pad": 1})
                else:
                    _cell(ax, x, y, .57, .31, PALE if visible else "white")
                    _text(ax, x, y, str(int(visible)), 11, bold=visible)

        for local_query in range(chunk):
            query = prefix + local_query
            _text(ax, left + .45, 1.04 - .38 * local_query, f"{query}  {tokens[query]}", 10)

    ax.axvline(3.60, ymin=.24, ymax=.94, color=RULE, lw=.8)
    _text(ax, .11, .24, r"Prefix $P=2$    New chunk $C=2$", 10, QUIET, align="left")
    _text(ax, 7.08, .24, "1 visible    0 hidden    Hatched 0 wrongly hidden",
          10, QUIET, align="right")


def plot(name, path):
    diagrams = {"tworeads": _two_reads, "offsetmask": _offset_mask}
    fig = Figure(figsize=(7.2, 2.16), dpi=250)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 7.2), ylim=(0, 2.16))
    ax.axis("off")
    diagrams[name](ax)
    fig.savefig(path, facecolor="white")

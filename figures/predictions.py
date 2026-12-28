"""Original diagrams for From tokens to predictions."""

from fractions import Fraction

from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from figures.attention import GOLD, INK, PALE, TEAL

WARM = "#fbebdf"
RULE = "#aec0c2"
QUIET = "#53636a"


def _text(ax, x, y, label, size=11, color=INK, *, bold=False, align="center"):
    ax.text(x, y, label, ha=align, va="center", fontsize=size,
            color=color, weight="bold" if bold else "normal")


def _cell(ax, x, y, width, height, color, *, edge=RULE, style="-"):
    ax.add_patch(Rectangle((x - width / 2, y - height / 2), width, height,
                           facecolor=color, edgecolor=edge, linewidth=.7,
                           linestyle=style))


def _arrow(ax, start, end, color=TEAL):
    ax.annotate("", end, start, arrowprops={
        "arrowstyle": "-|>", "color": color, "lw": 1.2,
        "shrinkA": 0, "shrinkB": 0,
    })


def _segments(ax):
    _text(ax, .18, 2.19, 'Text   "go home"', 13, bold=True, align="left")
    _text(ax, 3.24, 2.19, "\u2423 = one space", 10, QUIET)
    _text(ax, 5.73, 2.19, "Embedding table", 12, TEAL, bold=True)

    rows = (
        (1.42, "Characters", ("g", "o", "\u2423", "h", "o", "m", "e"), 10, .41),
        (.54, "Words", ("go  (3)", "home  (4)"), 6, .95),
    )
    for y, label, tokens, vocabulary_size, width in rows:
        _text(ax, .18, y + .14, label, 11, TEAL, bold=True, align="left")
        _text(ax, .18, y - .13, f"{len(tokens)} tokens", 10, QUIET, align="left")
        for index, token in enumerate(tokens):
            x = 1.30 + width / 2 + (width + .04) * index
            _cell(ax, x, y, width, .38, PALE)
            _text(ax, x, y, token, 11)

        # Keep every embedding cell at the same scale to compare row counts.
        step = .066
        for row in range(vocabulary_size):
            for column in range(8):
                x = 5.02 + column * step
                cell_y = y + ((vocabulary_size - 1) / 2 - row) * step
                _cell(ax, x, cell_y, .051, .051, TEAL, edge="none")
        _text(ax, 6.17, y, f"{vocabulary_size}\u00d78", 16, bold=True)

    _text(ax, 3.77, .54, "Token (ID)", 9.5, QUIET)
    ax.plot([4.65, 4.65], [.22, 2.06], color=RULE, lw=.8)
    _text(ax, 5.73, .12, "Vocabulary rows \u00d7 features", 9.4, QUIET)


def _counts(ax):
    counts = ((3, 0, 0), (1, 1, 2), (0, 0, 1))
    prior = ("START", "go", "home")
    next_token = ("go", "home", "STOP")
    panels = ((.07, "Transition counts", False), (3.99, "Next-token probabilities", True))

    for offset, title, normalized in panels:
        _text(ax, offset + 1.60, 2.18, title, 12, TEAL, bold=True)
        _text(ax, offset + .38, 1.76, "Context", 9.5, QUIET)
        for column, token in enumerate(next_token):
            _text(ax, offset + 1.08 + .65 * column, 1.76, token, 10)
        for row, (token, values) in enumerate(zip(prior, counts)):
            y = 1.40 - .45 * row
            warm = token == "go"
            _text(ax, offset + .38, y, token, 10.5,
                  GOLD if warm else INK, bold=warm)
            for column, value in enumerate(values):
                x = offset + 1.08 + .65 * column
                fill = WARM if warm else PALE if value else "white"
                _cell(ax, x, y, .64, .42, fill)
                label = str(Fraction(value, sum(values))) if normalized else str(value)
                _text(ax, x, y, label, 11.5, bold=warm)

    _arrow(ax, (3.13, .95), (3.99, .95), GOLD)
    _text(ax, 3.56, 1.21, "Divide by", 9.5, GOLD)
    _text(ax, 3.56, .71, "row total", 9.5, GOLD)
    _text(ax, 3.60, .12, "Row totals   3, 4, 1", 10, QUIET)


def _shifted(ax):
    inputs = (("START", "go", "go"),
              ("START", "go", "PAD"),
              ("START", "go", "home"))
    targets = (("go", "go", "STOP"),
               ("go", "STOP", "PAD"),
               ("go", "home", "STOP"))
    panels = (
        (1.09, "Inputs", inputs, PALE),
        (3.11, "Targets", targets, WARM),
    )
    for offset, title, rows, shade in panels:
        _text(ax, offset + .65, 2.23, title, 12, TEAL, bold=True)
        for column in range(3):
            _text(ax, offset + .65 * column, 1.86, str(column + 1), 9.5, QUIET)
        for row, tokens in enumerate(rows):
            for column, token in enumerate(tokens):
                x, y = offset + .65 * column, 1.53 - .43 * row
                pad = token == "PAD"
                _cell(ax, x, y, .62, .38, "white" if pad else shade,
                      style="--" if pad else "-")
                _text(ax, x, y, token, 10, QUIET if pad else INK)
    for row, sentence in enumerate(("go go", "go", "go home")):
        _text(ax, .09, 1.53 - .43 * row, sentence, 9.5, align="left")
    _text(ax, 2.76, .22, "Shaded targets contribute 8 loss terms.", 10, GOLD)
    ax.plot([4.79, 4.79], [.12, 2.34], color=RULE, lw=.8)

    _text(ax, 5.99, 2.23, "Causal visibility", 12, TEAL, bold=True)
    _text(ax, 5.99, 1.94, "Keys \u2192    Queries \u2193", 9.5, QUIET)
    for offset, valid_positions, label in ((5.08, 3, "Two words"), (6.22, 2, "One word")):
        for query in range(3):
            for key in range(3):
                visible = key <= query < valid_positions
                padded = key >= valid_positions or query >= valid_positions
                x, y = offset + .29 * key, 1.53 - .29 * query
                _cell(ax, x, y, .26, .26, TEAL if visible else "white",
                      style="--" if padded else "-")
        _text(ax, offset + .29, .62, label, 9.5)
    _text(ax, 5.99, .22, "Filled = visible to scored queries", 8.6, QUIET)


def _paths(ax):
    _text(ax, 2.78, 2.24, "First token", 11, TEAL, bold=True)
    _text(ax, 4.71, 2.24, "Second token", 11, TEAL, bold=True)
    _text(ax, 6.17, 2.24, "Joint probability", 11, TEAL, bold=True)

    root = (.51, 1.11)
    _text(ax, *root, "Start", 11, bold=True)

    branches = (
        ("A", 1.62, .60, ((1.89, .55, "Greedy"), (1.38, .45, ""))),
        ("B", .60, .40, ((.85, .90, "Most probable"), (.34, .10, ""))),
    )
    for first, y, probability, children in branches:
        color = TEAL if first == "A" else GOLD
        x = 2.78
        _cell(ax, x, y, .36, .33, PALE if first == "A" else WARM)
        _text(ax, x, y, first, 11, color, bold=True)
        _arrow(ax, (root[0] + .28, root[1]), (x - .22, y), color)
        _text(ax, 1.66, (root[1] + y) / 2 + (.17 if first == "A" else -.17),
              f"{probability:.2f}", 10.5, color)

        for second, (end_y, conditional, explanation) in zip("AB", children):
            edge_color = color if explanation else QUIET
            _arrow(ax, (x + .22, y), (4.49, end_y), edge_color)
            _text(ax, 3.76, (y + end_y) / 2 + (.16 if second == "A" else -.16),
                  f"{conditional:.2f}", 10.5, edge_color)
            _text(ax, 4.71, end_y, second, 11, edge_color, bold=bool(explanation))
            _text(ax, 5.13, end_y, f"{first}{second}   {probability * conditional:.2f}",
                  11, edge_color, bold=bool(explanation), align="left")
            if explanation:
                _text(ax, 6.00, end_y, explanation, 10, color,
                      bold=True, align="left")


def _contexts(ax):
    for boundary in (2.14, 4.43):
        ax.plot([boundary, boundary], [.11, 2.34], color=RULE, lw=.8)

    for center, heading, mechanism, tokens in (
        (1.06, "Causal", "Causal self-attention", ("START", "go")),
        (3.28, "Masked", "Full self-attention", ("go", "[MASK]", "STOP")),
    ):
        _text(ax, center, 2.23, heading, 12, TEAL, bold=True)
        _text(ax, center, 1.85, mechanism, 10, QUIET)
        for index, token in enumerate(tokens):
            x = center + .63 * (index - (len(tokens) - 1) / 2)
            is_query = index == 1
            _cell(ax, x, 1.45, .60, .37, PALE, edge=TEAL if is_query else RULE)
            _text(ax, x, 1.45, token, 9.5, TEAL if is_query else INK, bold=is_query)
        query_x = center + (.315 if len(tokens) == 2 else 0)
        _arrow(ax, (query_x, 1.23), (center, .61))
        _cell(ax, center, .34, 1.40, .36, WARM)
        _text(ax, center, .34, "Predict home", 10.5, GOLD, bold=True)

    _text(ax, 5.81, 2.23, "Encoder\u2013decoder", 12, TEAL, bold=True)
    _text(ax, 5.17, 1.86, "Source (full)", 9.5)
    _text(ax, 6.52, 1.86, "Target (causal)", 9.5)
    for x, label in ((4.89, "go"), (5.46, "go"), (6.21, "START"), (6.82, "go")):
        _cell(ax, x, 1.56, .54 if label != "START" else .61, .32, PALE)
        _text(ax, x, 1.56, label, 9.5)
    _text(ax, 5.17, 1.26, r"Encoder $K,V$", 9.4, TEAL)
    _text(ax, 6.52, 1.26, r"Decoder $Q$", 9.4, TEAL)
    _arrow(ax, (5.17, 1.09), (5.68, .92))
    _arrow(ax, (6.52, 1.09), (6.02, .92))
    _text(ax, 5.85, .78, "Cross-attention", 10, TEAL)
    _arrow(ax, (5.85, .64), (5.85, .54))
    _cell(ax, 5.85, .34, 1.40, .36, WARM)
    _text(ax, 5.85, .34, "Predict home", 10.5, GOLD, bold=True)


def plot(name, path):
    diagrams = {
        "segments": _segments,
        "counts": _counts,
        "shifted": _shifted,
        "paths2": _paths,
        "contexts": _contexts,
    }
    fig = Figure(figsize=(7.2, 2.4), dpi=240)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 7.2), ylim=(0, 2.4))
    ax.axis("off")
    diagrams[name](ax)
    fig.savefig(path, facecolor="white")

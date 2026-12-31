"""The four readings in five arrangements. One drawing serves web and print."""
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from figures.attention import INK, TEAL, PALE


def plot(name, path):
    fig = Figure(figsize=(7.2, 2.25), dpi=250)
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, 16), ylim=(0, 5))
    ax.axis("off")

    def label(x, y, text, bold=False, size=11):
        ax.text(x, y, text, ha="center", va="center", color=INK,
                fontsize=size, weight="bold" if bold else "normal")

    def cell(x, y, value, shade=False, w=1, h=1):
        ax.add_patch(Rectangle((x-w/2, y-h/2), w, h, edgecolor=TEAL, lw=.7,
                               facecolor=PALE if shade else "white"))
        label(x, y, value, shade)

    if name == "crease":
        for k, (title, values, contrast) in enumerate([
                ("Flat slip", [2]*4, 0), ("Vertical crease", [1, 3]*2, 2),
                ("Horizontal crease", [1, 1, 3, 3], 0)]):
            x = 2.8+5.2*k
            label(x, 4.47, title, True)
            for i, v in enumerate(values):
                cell(x-.57+i%2*1.14, 3.1-i//2*1.14, v, v == 3, 1.14, 1.14)
            label(x, .7, f"mean 2    contrast {contrast}")
    elif name == "seams":
        for k, title in enumerate(["First windows", "Shifted windows", "Second means"]):
            x = 1.15+5.2*k
            label(x+1.65, 4.6, title, True)
            for i in range(4):
                for j in range(4):
                    inside = i in (1, 2) and j in (1, 2)
                    v = [[2, 4], [6, 9]][i//2][j//2]
                    if k == 2:
                        v = [[2, 3, 3, 4], [4, 5.25, 5.25, 6.5],
                             [4, 5.25, 5.25, 6.5], [6, 7.5, 7.5, 9]][i][j]
                    cell(x+.55+1.1*j, 3.55-.9*i, v, inside, 1.1, .9)
            for t in ([0, 2, 4] if k == 0 else [0, 1, 3, 4]):
                ax.plot([x+t*1.1]*2, [.4, 4], color=INK, lw=1.55)
                ax.plot([x, x+4.4], [.4+.9*t]*2, color=INK, lw=1.55)
    elif name == "strings":
        for i, (desc, row) in enumerate([
                ("Start", ["2", "4", "6", "9"]), ("One round", ["3", "4", "19/3", "15/2"]),
                ("Two rounds", ["7/2", "40/9", "107/18", "83/12"])]):
            y = 3.47-1.39*i
            label(2, y, desc, True)
            ax.plot([5, 14], [y, y], color=INK, lw=1.5, zorder=0)
            for j, val in enumerate(row):
                if i == 0:
                    label(5+j*3, 4.57, "abcd"[j], True)
                cell(5+j*3, y, val, j >= 3-i, 2.06, .97)
    elif name == "words":
        for j, v in enumerate([2, 4, 6, 9]):
            label(4.4+j*2, 4.28, f"{'abcd'[j]} = {v}", True)
        label(13.7, 4.28, "Read", True)
        for i, desc in enumerate(["Top", "Bottom"]):
            y = 2.95-1.34*i
            label(1.7, y, desc, True)
            for j in range(4):
                cell(4.4+j*2, y, "3/8" if j//2 == i else "1/8", j//2 == i, 2, 1.28)
            label(13.7, y, ["33/8", "51/8"][i], True)
        label(8, .42, "Each word distributes one unit across the four patches.")
    elif name == "drawer":
        for j, (title, a, b) in enumerate([
                ("Exponentials", ["32", "8"], ["1", "16"]),
                ("Choose a caption", ["4/5", "1/5"], ["1/17", "16/17"]),
                ("Choose an image", ["32/33", "1/3"], ["1/33", "2/3"])]):
            x = 2.85+j*5.2
            label(x-.2, 4.53, title, True)
            for i in range(2):
                label(x-.54+1.93*i, 3.61, ["Below", "Above"][i], size=10)
                label(x-2.03, 2.57-i*1.26, ["I", "II"][i], True)
                for t in range(2):
                    cell(x-.54+1.93*t, 2.57-i*1.26, [a, b][i][t], t == i, 1.93, 1.26)
        label(8, .28, "Rows index photographs I and II. Columns index captions.", size=10)
    else:
        raise ValueError(name)
    fig.savefig(path, facecolor="white")

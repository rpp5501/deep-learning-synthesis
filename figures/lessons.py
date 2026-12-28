"""Small diagrams for the derivations. Dimensions are in figure inches."""
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from figures.attention import GOLD, INK, PALE, TEAL

WARM = "#fbebdf"


def plot(name, path):
    fig = Figure(figsize=(7.2, 2.05), dpi=220)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 7.2), ylim=(0, 2.05))
    ax.axis("off")

    def text(x, y, s, color=INK, size=11, bold=False):
        ax.text(x, y, s, ha="center", va="center", fontsize=size,
                weight="bold" if bold else "normal", color=color)

    def box(x, y, s, w=1.24, warm=False, size=11):
        ax.add_patch(Rectangle((x-w/2, y-.2), w, .40, lw=0,
                               facecolor=WARM if warm else PALE))
        text(x, y, s, GOLD if warm else INK, size)

    def arrow(x, y, u, v, c=TEAL):
        ax.annotate("", (u, v), (x, y), arrowprops=dict(
            arrowstyle="-|>", color=c, lw=1.4, shrinkA=0, shrinkB=0))

    if name == "independent":
        for y, h in [(1.65, 1), (1.10, 2)]:
            box(1.22, y, rf"$Q_{h}, K_{h}: 3×2$     $V_{h}: 3×1$", 2.34, size=10)
            arrow(2.41, y, 2.69, y)
            box(3.32, y, rf"$A_{h}: 3×3$", 1.21, size=10)
            arrow(3.96, y, 4.24, y)
            box(4.88, y, rf"$Y_{h}: 3×1$", 1.2, size=10)
            arrow(5.51, y, 5.91, 1.38)
        box(6.54, 1.38, "Join  3×2", 1.19, True, 10)
        arrow(6.54, 1.14, 6.54, .67)
        for x, width, label in [(6.48, 1.3, r"$W^O: 2×2$"), (4.84, 1.37, "Add X · LN₁"),
                                (2.95, 1.86, "FF  3×2 → 3×1 → 3×2"),
                                (.85, 1.56, "Add Z · LN₂")]:
            box(x, .41, label, width, size=9.4)
        for a, b in [(5.8, 5.56), (4.13, 3.91), (1.99, 1.66)]:
            arrow(a, .41, b, .41)
        text(4.84, .096, "Z   3×2", TEAL, 9, True)
        text(.85, .096, "Output   3×2", TEAL, 9, True)
    elif name == "frozen":
        fig.set_size_inches(7.2, 2.45)
        ax.set_ylim(0, 2.45)
        box(1.12, 2.22, r"$X$", 1.45, size=13)
        arrow(1.91, 2.22, 2.72, 2.22)
        box(3.60, 2.22, r"$V=XW^V$", 1.64, size=13)
        arrow(4.48, 2.22, 5.29, 2.22)
        box(6.08, 2.22, r"$Y=AV$", 1.45, size=13)

        text(1.77, 1.82, "Project each token", TEAL, 11, True)
        text(5.43, 1.82, "Project and mix", TEAL, 11, True)
        ax.plot([3.60, 3.60], [.36, 1.91], color="#b2c8c9", lw=.8)
        ratios_by_input = (
            ((2, 5), (1, 5), (1, 4)),
            ((1, 5), (2, 5), (1, 4)),
            ((2, 5), (2, 5), (1, 2)),
        )
        for offset, destination in [(0, "v"), (3.66, "y")]:
            for i in range(3):
                text(1.03 + .98*i + offset, 1.56, rf"${destination}_{i+1}$", TEAL, 12)
            for j, ratios in enumerate(ratios_by_input):
                y = 1.29 - .39*j
                text(.31 + offset, y, rf"$x_{j+1}$", TEAL, 12)
                for i, (n, d) in enumerate(ratios):
                    x = 1.03 + .98*i + offset
                    active = destination == "y" or i == j
                    ax.add_patch(Rectangle((x-.45, y-.17), .90, .34,
                                           facecolor=PALE if active else "white",
                                           edgecolor="#b2c8c9", lw=.6))
                    if destination == "y":
                        label = rf"$\frac{{{n}}}{{{d}}}W^V$"
                    else:
                        label = r"$W^V$" if active else r"$0$"
                    text(x, y, label, size=12)
        text(3.60, .16, r"Input rows $j$  ·  Destination columns $i$  ·  $D\times D$ blocks  ·  Shared $W^V$",
             size=10)
    elif name == "bptt":
        for i, x in enumerate((2.05, 4.15, 6.25)):
            text(x, 1.84, f"Input  {i+2}", TEAL, 10, True)
            arrow(x, 1.65, x, 1.40)
            box(x, 1.15, f"$h_{i+1}={2*i+2}$")
            box(x, .35, ("1/4", "1/2", "1")[i], warm=True)
            if i:
                arrow(x-1.43, 1.15, x-.67, 1.15)
                arrow(x-.67, .35, x-1.43, .35, GOLD)
                text(x-1.05, .6, "× ½", GOLD, 10)
        text(.62, 1.15, "State", TEAL, 10, True)
        text(.62, .35, "Gradient", GOLD, 10, True)
    elif name == "bottleneck":
        fig.set_size_inches(7.2, 1.10)
        ax.set_ylim(0, 1.10)
        for y, name_, states, answer in [(.81, "A", "2   4   6", "4.0"), (.30, "B", "4   4   6", "4.8")]:
            text(.2, y, name_, TEAL, 11, True)
            box(1.23, y, states, 1.46)
            arrow(2.02, y, 2.59, .55)
            box(5.39, y, states, 1.46)
            arrow(6.18, y, 6.56, y, GOLD)
            text(6.91, y, answer, GOLD, 11, True)
        box(3.16,.55,"6", .95)
        ax.plot([4.12,4.12], [.1,1.0], lw=1, color="#b2c8c9")
    elif name == "cell":
        box(.64, 1.59, r"$c_{t-1}$", 1.)
        arrow(1.16, 1.59, 1.76, 1.59)
        box(2.28, 1.59, r"$\times\, f_t$", .94)
        arrow(2.79, 1.59, 3.35, 1.59)
        box(3.66, 1.59, "+", .52)
        arrow(3.96, 1.59, 4.56, 1.59)
        box(5.1, 1.59, r"$c_t$", 1.)
        box(3.66, .52, r"$i_t\odot b_t$", 1.14, True)
        arrow(3.66, .75, 3.66, 1.34, GOLD)
        box(5.1, .52, r"$o_t\odot\tanh$", 1.3, True)
        arrow(5.1, 1.34, 5.1, .76)
        arrow(5.8, .52, 6.24, .52)
        box(6.68, .52, r"$h_t$", .78)
        text(1.48, .73, "Gates and candidate", GOLD, 10, True)
        text(1.48, .36, r"depend on $u_t,\ h_{t-1}$")
        arrow(2.72, .52, 3.02, .52, GOLD)
    elif name == "paths":
        for y, label, formula, val in [(1.46, "Stored values", "0.4 + 0.1 + 0.1", "+0.6"),
                                       (.56, "First score", "0.4 × (2 − 4)", "−0.8")]:
            warm = y < 1
            box(.98, y, label, 1.86, warm)
            arrow(1.97, y, 2.35, y, GOLD if warm else TEAL)
            box(3.38, y, formula, 1.96, warm)
            text(4.86, y, val, GOLD if warm else TEAL, 12, True)
            arrow(5.27, y, 5.91, 1.02, GOLD if warm else TEAL)
        text(6.51, 1.4, "NET", TEAL, 9, True)
        text(6.51, .97, "−0.2", INK, 17, True)
    elif name == "windows":
        ax.set_position([.08, .20, .89, .73])
        ax.axis("on")
        ax.set(xlim=(-4,4), ylim=(0,1.8), yticks=[0, .75, 1.5], xticks=range(-4,5))
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#c8d6d7", lw=.7)
        ax.tick_params(length=0, pad=4, colors=INK, labelsize=10)
        q = np.linspace(-4,4,301)
        for c, color in [(-1, TEAL), (1, GOLD)]:
            ax.plot(q, np.tanh(q-c+1)-np.tanh(q-c-1), color=color, lw=2)
            text(c*2.65, 1.38, f"Center {c:+}", color, 10, True)
        text(3.45, .52, "query", INK, 9)
    elif name == "heads":
        for y, label, a, b, c in [(1.37,"Both", "(0, 8)", "(1, 8)", "7"),
                                   (.58,"Uniform only", "(−4, 4)", "(−3, 4)", "7")]:
            for x, val in zip((.97, 2.85, 4.75, 6.54), (label, a, b, c)):
                box(x, y, val, 1.65 if x < 6 else 1.09, y < 1)
        for x, s in zip((.97, 2.85, 4.75, 6.54), ("HEADS", "UPDATE", "ADD (1, 0)", "GAP")):
            text(x, 1.87, s, TEAL, 9, True)
        text(3.6, .14, "Both center to (−3.5, 3.5)", TEAL, 10)
    elif name == "orders":
        for y, title, pre in [(1.53, "Pre-LN", True), (.50, "Post-LN", False)]:
            text(.58, y, title, TEAL, 10, True)
            text(1.37, y, "x", INK, 13)
            ax.plot([1.59,1.59,4.95 if pre else 3.46], [y,y+.39,y+.39], lw=1, color=TEAL)
            for i, step in enumerate(("Norm", "Branch", "+") if pre else ("Branch", "+", "Norm")):
                x = 1.97 + i*1.49
                arrow(x-.48, y, x-.05, y)
                box(x+.5, y, step, 1.04, step == "Norm", 10)
                if step == "+":
                    arrow(x, y+.39, x+.45, y+.39)
                    arrow(x+.48, y+.39, x+.48, y+.22)
            arrow(6.03, y, 6.55, y)
            text(6.88, y, "out", INK, 10)
    elif name == "center":
        # Left, actual mean subtraction. Right, the centered plane for D=3.
        text(1.65, 1.91, "Remove the mean", TEAL, 10, True)
        text(5.40, 1.91, "Within the centered plane", TEAL, 10, True)
        ax.plot([.30, 3.03], [.39,.39], color=TEAL, lw=1.5)
        arrow(.60, .39, 2.15, 1.53, INK)
        arrow(2.15, 1.53, 2.15, .40, GOLD)
        arrow(.60, .39, 2.15, .39)
        text(1.1, 1.13, "x", INK, 12)
        text(2.72, 1.04, "shift", GOLD, 10)
        text(1.37, .15, "centered z", TEAL, 10)
        t = np.linspace(-1.18,1.18,90)
        ax.plot(4.45+.96*np.cos(t), .97+.83*np.sin(t), color="#b2c8c9")
        arrow(4.45,.97,5.41,.97)
        arrow(5.41,.97,6.65,.97,GOLD)
        arrow(5.41,.97,5.41,1.70,INK)
        text(4.88,.75,"z",TEAL)
        text(6.15,.69,"radial",GOLD,10)
        text(4.86,1.53,"tangent",INK,10)
    elif name == "mask":
        for j in range(4):
            x = 2.09 + j*1.36
            text(x,1.86, ("Old" if j < 2 else "New")+f"  {j}",TEAL,10,True)
            for i in range(2):
                y=1.33-.58*i
                box(x,y,"read" if j <= 2+i else "hidden",1.29,j>2+i)
        for i in range(2):
            text(.70,1.33-.58*i,f"Query {i+2}")
        text(3.6,.2,"Two cached keys   /   two new queries   /   absolute indices",TEAL,10)
    elif name == "merge":
        for x, s, a, b in [(.94,"KEY", "Middle", "Two outer"), (2.79,"ORIGIN", "0", "ln 2"),
                           (4.45,"LOCAL  (d, z)", "(1, 4)", "(2, 8)"),
                           (6.27,"AT  ln 2", "(0.5, 2)", "(2, 8)")]:
            text(x,1.86,s,TEAL,9,True)
            box(x,1.34,a,1.53,True)
            box(x,.8,b,1.53)
        text(3.6,.24,"Combine in the last column     →     10 / 2.5 = 4",INK,11,True)
    elif name == "tiles":
        for i in range(6):
            for j in range(9):
                shade = GOLD if i//2==1 and j//3==1 else TEAL if i//2==1 else PALE
                ax.add_patch(Rectangle((.48+.37*j+.06*(j//3),1.56-.245*i-.06*(i//2)),
                                       .35,.22,facecolor=shade))
        text(2.21,1.92,"9 KEYS   /   3 PER TILE",TEAL,9,True)
        text(2.21,.095,"6 queries in pairs",INK,10)
        text(5.58,1.54,"Current score tile",GOLD,11,True)
        text(5.58,1.1,"2 rows × 3 columns",INK,11)
        text(5.58,.55,"Carry two summaries",TEAL,10,True)
        text(5.58,.24,"across this strip",TEAL,10)
    else:
        raise ValueError(name)
    fig.savefig(path,facecolor="white")

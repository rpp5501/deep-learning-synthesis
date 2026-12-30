"""Queue occupancy, residual paths and the loss of a sampled read."""
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from figures.attention import INK, TEAL, PALE
from figures.predictions import WARM


def plot(name, path):
    fig = Figure(figsize=(7.2, 2.25), dpi=250)
    ax = fig.add_axes([0, 0, 1, 1])
    if name == "bets":
        ax.set_position([.09, .21, .88, .72])
        p = np.linspace(0, 1, 301)
        soft, hard = (4-6*p)**2, 16-12*p
        ax.fill_between(p, soft, hard, color=PALE)
        ax.plot(p, hard, color=INK, lw=1.8)
        ax.plot(p, soft, color=TEAL, lw=2, ls="--")
        ax.vlines(2/3, 0, 8, color=INK, linestyle=":")
        ax.scatter([2/3, 2/3], [0, 8], color=INK, zorder=5)
        ax.text(.34, 13.4, "Mean loss on a draw", color=INK)
        ax.text(.12, 3, "Loss on the mean", color=TEAL)
        ax.text(.68, 4.1, "gap = 8", color=INK)
        ax.set(xticks=[0, .25, .5, 2/3, 1], xticklabels=["0", "¼", "½", "2/3", "1"],
               yticks=[0,4,8,12,16], ylabel="Squared loss", ylim=(-.6,17),
               xlim=(0,1), xlabel="Probability of A")
        ax.xaxis.labelpad = 0
        ax.spines[["right", "top"]].set_visible(False)
    else:
        ax.axis("off")
        ax.set(xlim=(0, 10), ylim=(0, 3.6))
        def label(x, y, t, bold=False):
            ax.text(x, y, t, color=INK, fontsize=11, va="center", ha="center",
                    weight="bold" if bold else "normal")
        def box(x, y, t, color, w=1):
            ax.add_patch(Rectangle((x-w/2,y-.31),w,.62,facecolor=color,edgecolor=INK,
                                   linestyle="--" if t=="free" else "-",linewidth=.9))
            label(x,y,t)
        if name == "queues":
            for x, title in zip([1.12,3.47,5.97,8.61],["Arrival", "A takes", "B takes", "Bypass"]):
                label(x,3.13,title,True)
            for y, order in [(2.11,"abcd"),(1.04,"cbad")]:
                label(1.12,y,"  ".join(order))
                for i,t in enumerate([*order[:2],"d","free"]):
                    box(2.91+1.12*i+.26*(i//2), y, t, [PALE,PALE,WARM,"white"][i])
                label(8.61,y, "c  →  6" if order[2]=="c" else "a  →  2",True)
            label(5,.29,"a = 2            b = 4            c = 6            d = 9")
        elif name == "retry":
            for x,t in zip([1.1,3.05,5.35,7.38,9.1],["Policy","Input","Expert update","Sum","Output"]):
                label(x,3.2,t,True)
            for y,t,u,v,col in [(2.36,"No limit","A     +6",12,PALE),
                                  (1.49,"Drop","skip    0",6,"white"),
                                  (.62,"Retry","B   +12",18,WARM)]:
                label(1.1,y,t)
                label(3.05,y,"c = 6")
                box(5.35,y,u,col,1.86)
                label(7.38,y,"6 + "+str(v-6))
                label(9.1,y,str(v),True)
                for x in (3.86,6.59,8.3):
                    label(x,y,"→")
        else:
            raise ValueError(name)
    fig.savefig(path, facecolor="white")

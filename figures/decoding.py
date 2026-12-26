"""Diagrams for rotary positions, cache layout and memory."""
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from figures.attention import GOLD, INK, PALE, TEAL


def plot(name, path):
    fig = Figure(figsize=(7.2, 2.1), dpi=220)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 7.2), ylim=(0, 2.1))
    ax.axis("off")

    def label(x, y, text, color=INK, size=11, align="center"):
        ax.text(x, y, text, color=color, ha=align, va="center", fontsize=size)

    if name == "rotation":
        for i, angle in enumerate((0, np.pi / 2, np.pi)):
            x, y = 1.2 + i * 2.4, 1.18
            arc = np.linspace(0, 2*np.pi, 100)
            ax.plot(x+.74*np.cos(arc), y+.74*np.sin(arc), color="#c8d6d7")
            ax.plot([x-.8, x+.8], [y,y], color="#c8d6d7")
            ax.plot([x,x], [y-.8,y+.8], color="#c8d6d7")
            for a,c in ((angle,TEAL),(angle + np.pi/3,GOLD)):
                ax.annotate("", (x+.76*np.cos(a),y+.76*np.sin(a)), (x,y),
                            arrowprops=dict(arrowstyle="-|>",color=c,lw=2.3))
            label(x,.18,["Original pair","Both +90°","Both +180°"][i])
    elif name == "cache":
        for i in range(3):
            x = 2.1 + 1.75*i
            label(x,1.9, f"Position {i}", TEAL if i<2 else GOLD)
            for y, symbol in ((1.4,"K"),(.87,"V")):
                ax.add_patch(Rectangle((x-.835,y-.24),1.67,.48, facecolor=PALE if i<2 else "#f8e8dd"))
                label(x,y,"$"+symbol+"_"+str(i)+"$",size=13)
        label(.55,1.4,"Keys")
        label(.55,.87,"Values")
        label(3,.27,"Reuse both positions",TEAL)
        label(5.6,.27,"Append once",GOLD)
    elif name == "memory":
        for i, groups in enumerate((32,8,1)):
            y = 1.72 - .66*i
            mib = 32*4096*groups*256*2/2**20
            label(.08,y,["MHA  /  32","GQA  /  8","MQA  /  1"][i],align="left")
            width = 4.4*mib/2048
            ax.add_patch(Rectangle((1.4,y-.18),width,.36,facecolor=[INK,TEAL,GOLD][i]))
            label(1.56+width,y,f"{mib:,.0f} MiB",align="left")
    else:
        raise ValueError(name)
    fig.savefig(path, facecolor="white")

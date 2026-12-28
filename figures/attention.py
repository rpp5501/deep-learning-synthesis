"""Render the same three-token example used by the executable checks."""
from math import exp

from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
import numpy as np

from scripts.attention import example, head

INK, TEAL, GOLD = "#15334a", "#006a64", "#ac4a25"
PALE = "#edf4f3"


def plot(name, path):
    fig = Figure(figsize=(7.2, 2.1), dpi=220)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, 7.2), ylim=(0, 2.1))
    ax.axis("off")

    def label(x, y, s, color=INK, size=12, weight="normal", ha="center"):
        ax.text(x, y, s, ha=ha, va="center", color=color, fontsize=size, weight=weight)

    q, k, v = example()
    a, y = head(q, k, v)
    if name == "bias":
        label(.05, 1.93, "A   COPY DOWN ROWS", TEAL, 11, "bold", "left")
        label(3.38, 1.93, "B   FIRST QUERY  /  MASS BY VALUE", TEAL, 11, "bold", "left")
        ax.axvline(3.2, color="#b7ccca", lw=1)
        for i, (symbol, n, d) in enumerate([("Q", 2, 2), ("K", 3, 2), ("V", 3, 1)]):
            x = .55 + i
            label(x, 1.6, rf"$b_{symbol.lower()}$  1×{d}", INK, 11)
            for j in range(d):
                left = x + (j-d/2)*.28
                ax.add_patch(Rectangle((left,1.31),.25,.14,color=GOLD))
                for r in range(n):
                    ax.add_patch(Rectangle((left,.86-r*.21),.25,.17,fc=PALE,ec=TEAL))
            label(x, 1.16, "↓", GOLD, 14)
            label(x, .21, f"{symbol}  {n}×{d}", INK, 11, "bold")
        for j in range(3):
            label(4.58+.79*j, 1.56, str(int(v[j,0])), INK, 11, "bold")
        label(6.83, 1.56, "read", INK, 11)
        for i, query in enumerate([q[:1], 2*q[:1]]):
            weights, read = head(query, k, v)
            y0 = 1.17 - .65*i
            label(3.82, y0, ["(1, 0)", "(2, 0)"][i], INK, 12)
            for j, mass in enumerate(weights[0].tolist()):
                x = 4.58 + .79*j
                label(x, y0, f"{mass:.3f}", INK, 11)
                ax.add_patch(Rectangle((x-.32,y0-.26),1.44*mass,.10,fc=[TEAL,GOLD][i]))
            label(6.83, y0, f"{read.item():.0f}", INK, 15, "bold")
    elif name == "read":
        for i, name_ in enumerate(["RECORD", "WEIGHT", "VALUE", "CONTRIBUTION"]):
            label([.58, 1.83, 3.03, 4.55][i], 1.90, name_, TEAL, 9, "bold")
        for i, h in enumerate([1.49, .94, .39]):
            ax.add_patch(Rectangle((.06,h-.225),5.3,.45, color=PALE, lw=0))
            label(.58,h,str(i+1))
            label(1.83,h,f"{a[0,i]:.1f}", TEAL, 13, "bold")
            label(2.48,h,"×")
            label(3.03,h,f"{v[i,0]:.0f}")
            label(3.7,h,"=")
            label(4.55,h,f"{a[0,i]*v[i,0]:.1f}", INK, 13, "bold")
            ax.plot([5.38,5.94], [h,.94], lw=1.1, color=TEAL)
        ax.add_patch(Rectangle((5.94,.47),1.19,.94, color=INK, lw=0))
        label(6.535,1.17,"OUTPUT","white",9,"bold")
        label(6.535,.83,f"{y[0,0]:.0f}","white",21,"bold")
    elif name == "weights":
        for j in range(3):
            label(2.08+j*1.22,1.9,f"KEY {j+1}", TEAL,9,"bold")
        label(6.25,1.9,"READOUT",GOLD,9,"bold")
        for i,h in enumerate([1.47,.92,.37]):
            label(.68,h,f"Query {i+1}",INK,11)
            for j in range(3):
                val=float(a[i,j])
                x=2.08+j*1.22
                ax.add_patch(Rectangle((x-.587,h-.25),1.174,.5,color=TEAL,alpha=val*1.86,lw=0))
                label(x,h,f"{val:.2f}", "white" if val>.32 else INK,13,"bold")
            label(5.43,h,"→",TEAL,15)
            label(6.25,h,f"{y[i,0]:.1f}",GOLD,14,"bold")
    elif name == "temperature":
        fig.set_size_inches(7.2, 1.35)
        # Compute both rows from the same scores. Bars share a probability scale.
        label(.06, 1.91, "TEMPERATURE", TEAL, 10, "bold", "left")
        label(2.98, 1.91, "WEIGHTS BY RECORD", TEAL, 10, "bold")
        label(5.97, 1.91, "READ WITH LAST VALUE", TEAL, 10, "bold")
        for x, title in zip((2.0, 2.98, 3.96, 5.4, 6.54), ("1", "2", "3", "6", "9")):
            label(x, 1.53, title, INK, 10, "bold")
        changed = v.clone()
        changed[-1] = 9
        for tau, height in [(1, 1.08), (.5, .47)]:
            weights, read = head(q[:1]/tau, k, v)
            label(.72, height, str(tau), INK, 12)
            for j, mass in enumerate(weights[0].tolist()):
                x = 2 + .98*j
                label(x, height, f"{mass:.3f}", INK, 10)
                ax.add_patch(Rectangle((x-.37,height-.29),1.65*mass,.10,fc=TEAL))
            label(5.4, height, f"{read.item():.2f}", INK, 12)
            label(6.54, height, f"{(weights @ changed).item():.2f}", GOLD, 12, "bold")
    elif name == "norms":
        ax.set_position([.12,.23,.83,.65])
        ax.axis("on")
        r=np.linspace(0,3,301)
        ax.set(xlim=(0,3.05),ylim=(0,.53),xticks=range(4),yticks=[0,.25,.5])
        ax.spines[:].set_visible(False)
        ax.grid(axis="y",color="#ccdadc",lw=.8)
        ax.tick_params(length=0, pad=5, colors=INK, labelsize=10)
        ax.plot(r,1/(1+np.exp(r**2)),color=TEAL,lw=2.5)
        ax.set_xlabel("Common norm  r",color=INK,labelpad=1,fontsize=10)
        label(0,.59,"WEIGHT ON THE OTHER TOKEN",TEAL,9,"bold","left")
        for x in (1,2):
            z=1/(1+exp(x*x))
            ax.scatter(x,z,color=GOLD,s=32,zorder=5)
            label(x+.1,z+.074,f"{z:.3f}",GOLD,11,"bold","left")
    else:
        raise ValueError(name)
    fig.savefig(path, facecolor="white")

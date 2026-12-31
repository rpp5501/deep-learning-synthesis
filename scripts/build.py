"""Assemble the LaTeX editions, with a small offline proof renderer for this chapter."""
import argparse
from functools import lru_cache
from pathlib import Path
import re
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
from matplotlib import image
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
from matplotlib.textpath import TextToPath
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from figures.attention import INK, TEAL, PALE
from figures import attention, decoding, lessons as diagrams, predictions, transformer, stability, inference, routing, structures
from scripts import equations, glossary, pdf_glossary
from scripts.references import BOOKS, MANIFEST, index_links, link_document, reading_map
from scripts.sources import verify

OUT = ROOT / "build"
W, H, LEFT, WIDTH = 540, 720, 47, 446
matplotlib.rcParams.update({"pdf.fonttype": 42, "mathtext.fontset": "dejavuserif"})
METRICS = TextToPath()


def read_pages(edition):
    master = (ROOT / f"{edition}.tex").read_text(encoding="utf-8")
    body = master.split(r"\begin{document}")[1].split(r"\end{document}")[0]
    for file in re.findall(r"\\input\{([^}]+)\}", body):
        raw = (ROOT / (file + ".tex")).read_text(encoding="utf-8")
        for page in re.split(r"(?m)(?=^\\lesson\{)", raw):
            if page.strip():
                blocks = re.split(r"\n\s*\n", page.strip())
                tag = re.fullmatch(r"\\lesson\{(.+?)\}\{(.+?)\}", blocks[0]).group(1)
                part, current = 1, []
                for block in blocks:
                    continuation = re.fullmatch(r"\\continued\{(.+)\}", block)
                    if continuation:
                        yield current
                        part += 1
                        current = [rf"\lesson{{{tag}-{part}}}{{{continuation.group(1)}}}"]
                    else:
                        current.append(block)
                yield current


@lru_cache(maxsize=8192)
def extent(s, size, bold, serif):
    font = FontProperties(family="DejaVu Serif" if serif else "DejaVu Sans",
                          size=size, weight="bold" if bold else "normal")
    return METRICS.get_text_width_height_descent(s, font, ismath=("$" in s))[0]


def lines(paragraph, width, size, serif):
    words = re.findall(r"(?:[^$\s]|\$[^$]+\$)+", paragraph)
    line = ""
    for word in words:
        candidate = (line + " " + word).strip()
        if extent(candidate, size, False, serif) > width:
            if line:
                yield line
            line = word
        else:
            line = candidate
    if line:
        yield line


def render(page, number, edition, numbers=()):
    """Draw one page. The numbers belong to its displayed equations, in order."""
    numbers = iter(numbers)
    tag, title = re.fullmatch(r"\\lesson\{(.+?)\}\{(.+?)\}", page[0]).groups()
    fig = Figure(figsize=(W/72, H/72), dpi=72)

    def label(x, top, s, size=11, color=INK, bold=False, serif=False, center=False):
        span = extent(s, size, bold, serif)
        start = x - span/2 if center else x
        if start < LEFT-1 or start+span > LEFT+WIDTH+1:
            raise ValueError(f"Overflow on {title}: {s}")
        baseline = serif and not center
        fig.text(x/W, 1-(top + (size if baseline else 0))/H, s, fontsize=size, color=color,
                 weight="bold" if bold else "normal", va="baseline" if baseline else "top",
                 ha="center" if center else "left",
                 family="DejaVu Serif" if serif else "DejaVu Sans")

    def bar(x, top, w, h, color):
        fig.add_artist(Rectangle((x/W, 1-(top+h)/H), w/W, h/H,
                                 transform=fig.transFigure, color=color, lw=0, zorder=-1))

    label(LEFT, 29, "DEEP LEARNING     /     VOL. II", 8.6, TEAL, True)
    label(LEFT+WIDTH-extent(tag,8.6,True,False), 29, tag, 8.6, TEAL, True)
    bar(LEFT, 48, WIDTH, 1, TEAL)
    label(LEFT, 66, title, 21, bold=True)
    compact = tag.startswith(("PREDICTIONS", "DECODER", "STABILITY", "INFERENCE", "ROUTING", "VISION", "GRAPHS", "MULTIMODAL")) or any(b.startswith("• ") for b in page) or tag.replace(" ", "") in {
        "ATTENTION/03-2", "ATTENTION/03-3", "RECALL/01", "PRACTICE/01", "SOLUTIONS/01",
        "BLOCKS/11", "BLOCKS/12", "BLOCKS/PRACTICE", "BLOCKS/SOLUTIONS", "BLOCKS/RECALL"
    }
    size, leading = (10.5, 14) if compact else (10.9, 16)
    top = 99 if compact else 107
    credit = None
    for block in page[1:]:
        s = " ".join(block.split())
        cmd = re.fullmatch(r"\\(topic|focus|chart|credit)\{(.+)\}", s)
        if cmd:
            kind, s = cmd.groups()
        elif s.startswith(r"\[") and s.endswith(r"\]"):
            kind, s = "equation", "$" + s[2:-2].strip() + "$"
        elif s.startswith("\\") or s.count("$") % 2:
            raise ValueError(f"Unsupported TeX in {title}: {s}")
        else:
            kind = "body"
        if kind != "equation":  # Inside a line, put limits beside the sign, clear of the next line.
            s = re.sub(r"(\\(?:sum|prod|max|min|lim))_", r"\1{}_", s)
        if kind == "credit":
            credit = s
        elif kind == "topic":
            label(LEFT, top+5, s, 12.2, TEAL, True)
            top += 24
        elif kind == "chart":
            img = image.imread(OUT / f"{s}.png")
            h = WIDTH * img.shape[0] / img.shape[1]
            fig.add_axes([LEFT/W, 1-(top+h)/H, WIDTH/W, h/H]).imshow(img)
            fig.axes[-1].axis("off")
            top += h + 10
        elif kind == "equation":
            mark = f"({next(numbers)})"
            room = extent(mark, 9.5, False, True)
            span, height, descent = METRICS.get_text_width_height_descent(
                s, FontProperties(family="DejaVu Sans", size=13), ismath=True)
            # Center the formula unless a long one would touch its number.
            label(min(W/2, LEFT+WIDTH-room-6-span/2), top+2, s, 13, center=True)
            label(LEFT+WIDTH-room, top+2+height-descent-9.5, mark, 9.5, "#41576a", serif=True)
            # Large operators put their bounds above and below the baseline.
            if r"\sum" in s or r"\prod" in s:
                top += 49 if r"\sum" in s else 48
            else:
                top += 43 if r"\frac" in s else 34
        elif kind == "focus":
            rows = list(lines(s, WIDTH-30, 10.4, False))
            bar(LEFT, top, WIDTH, len(rows)*15+16, PALE)
            bar(LEFT, top, 2.5, len(rows)*15+16, TEAL)
            for row in rows:
                label(LEFT+13, top+9, row, 10.4)
                top += 15
            top += 24
        elif s.startswith("• "):
            label(LEFT, top, "•", size, TEAL, serif=True)
            for row in lines(s[2:], WIDTH-13, size, True):
                label(LEFT+13, top, row, size, serif=True)
                top += leading
            top += 4
        else:
            for row in lines(s, WIDTH, size, True):
                label(LEFT, top, row, size, serif=True)
                top += leading
            top += 6 if compact else 8
    if not credit:
        raise ValueError("Missing source or exercise note: " + title)
    notes = list(lines(credit, WIDTH, 8.5, False))
    footer = H-50-12*len(notes)
    if top > footer-3:
        raise ValueError(f"Page overflow: {title} by {top-footer+3:.1f} pt")
    for i, row in enumerate(notes):
        label(LEFT, footer+12*i, row, 8.5, "#41576a")
    bar(LEFT, H-40, WIDTH, .6, "#becfcd")
    label(LEFT+WIDTH-19, H-30, f"{number:02}", 9, bold=True)
    return fig, title


def contents(edition):
    result = {}
    for i, page in enumerate(read_pages(edition), 1):
        tag, title = re.fullmatch(r"\\lesson\{(.+?)\}\{(.+?)\}", page[0]).groups()
        key = re.sub(r"\s*/\s*", "/", tag)
        if key in result:
            raise ValueError(f"Duplicate page tag {key}")
        result[key] = (i, title)
    return result


def offline(edition, pages, lessons, available, book, linked=False):
    current = contents(edition)
    draft = OUT / f"{edition}.draft.pdf"
    with PdfPages(draft, metadata={"Title": "Deep Learning  /  Attention  /  " + edition}) as pdf:
        listed = list(read_pages(edition))
        index = equations.numbers(listed)
        for n, (page, tag) in enumerate(zip(listed, current, strict=True), 1):
            figure, _ = render(page, n, edition, index[tag])
            pdf.savefig(figure, dpi=240)
    versions = [("", set())]
    if available:
        versions.append(("-local", available))
    if linked:
        versions.append(("-glossary", set()))
    for suffix, copies in versions:
        # Reopen the draft each time. Saving merges equal links on different pages.
        with pymupdf.open(draft) as doc:
            doc.set_toc([[1, title, n] for n, title in current.values()])
            resolve = None
            if suffix == "-glossary":
                from scripts import compact  # It reads this module.
                ids = compact.drive_sources()
                resolve = compact.own_copy(ids) if ids else None
            link_document(doc, list(current), pages, lessons, copies, resolve, book)
            if suffix == "-glossary":
                titles = {tag: title for tag, (_, title) in current.items()}
                print("%d glossary entries on %d extra pages" %
                      pdf_glossary.add(doc, titles, glossary.load()))
            doc.save(OUT / f"{edition}{suffix}.pdf", deflate=True, garbage=3)
    draft.unlink()
    print(edition, len(current), "pages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pandoc", action="store_true", help="Offline HTML with MathML via Pandoc")
    mode.add_argument("--latex", action="store_true", help="Use Tectonic without PDF navigation")
    mode.add_argument("--local-links", action="store_true", help="Also link to books in sources/")
    parser.add_argument("--glossary", action="store_true",
                        help="Also save PDF copies whose symbols open a glossary at the back")
    args = parser.parse_args()
    if args.glossary and (args.pandoc or args.latex):
        parser.error("--glossary applies to the portable PDFs. The HTML always has definitions.")
    OUT.mkdir(exist_ok=True)
    available = set()
    if args.local_links:
        for name, spec in BOOKS.items():
            status = verify(ROOT / "sources", spec)
            if status == "missing":
                continue
            if status not in ("verified", "page count only"):
                parser.error(f"{name}: {status}")
            print(name, status, flush=True)
            available.add(name)
        if not available:
            parser.error("No books in sources/. Omit --local-links for public links.")
    pages, lessons = contents("book"), reading_map()
    book = equations.numbers(read_pages("book"))
    glossary.check(glossary.load(), pages)
    index_links(lessons, pages, available, OUT)
    plotters = {"attention": attention.plot, "decoding": decoding.plot, "lessons": diagrams.plot,
                "predictions": predictions.plot, "transformer": transformer.plot,
                "stability": stability.plot, "inference": inference.plot, "routing": routing.plot,
                "structures": structures.plot}
    for group, charts in MANIFEST["figures"].items():
        for chart in charts:
            plotters[group](chart, OUT / f"{chart}.png")
    for edition in ("book", "review"):
        if args.pandoc:
            from scripts.pandoc_html import export
            export(edition, read_pages(edition), contents(edition), pages, lessons, OUT, book)
        elif args.latex:
            # Keep native drafts separate from reviewed, linked portable editions.
            native = OUT / "latex"
            native.mkdir(exist_ok=True)
            subprocess.run(["tectonic", "--outdir", str(native), edition+".tex"], cwd=ROOT, check=True)
        else:
            offline(edition, pages, lessons, available, book, args.glossary)

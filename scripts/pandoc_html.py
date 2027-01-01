"""Export the same lesson blocks as self-contained HTML with native MathML."""
import base64
from html import escape
import re
import shutil
import struct
import subprocess

from figures.widgets import ALT
from scripts import equations, glossary, links
from scripts.references import EXERCISES, RECALL, REPO, ROOT, STARTS, section


def as_latex(block):
    """Expand book macros before Pandoc's LaTeX reader can drop their contents."""
    cmd = re.fullmatch(r"\\(lesson|topic|focus|credit|chart)\{(.+)\}", block, re.S)
    if not cmd:
        return block
    kind, body = cmd.groups()
    if kind == "lesson":
        return r"\section{" + body.split("}{", 1)[1] + "}"
    if kind == "topic":
        return r"\subsection{" + body + "}"
    if kind == "chart":
        return r"\includegraphics{build/" + body + ".png}"
    if kind == "focus":
        return r"\begin{quote}" + body + r"\end{quote}"
    return r"\textit{" + body + "}"


def embed(match):
    name = match.group(1)
    png = (ROOT / "build" / (name+".png")).read_bytes()
    width, height = struct.unpack(">II", png[16:24])
    data = base64.b64encode(png).decode("ascii")
    return (f'<img alt="{escape(ALT[name])}" width="{width}" height="{height}" '
            f'src="data:image/png;base64,{data}">')


# The lesson titles are questions, so Contents names each chapter plainly.
CHAPTERS = {
    "ATTENTION": "Attention", "RECURRENCE": "Recurrence and cross-attention", "BLOCKS": "Transformer blocks",
    "POSITION": "Positions and decoding", "TILES": "Exact attention in tiles",
    "PREDICTIONS": "From tokens to predictions", "DECODER": "A working decoder",
    "STABILITY": "Position and stability", "INFERENCE": "Inference and long contexts",
    "ROUTING": "Conditional computation", "VISION": "Vision transformers", "GRAPHS": "Graph neural networks",
    "MULTIMODAL": "Multimodal transformers", "TRANSFER": "Delayed assessment", "RECALL": "Recall sheets",
}


def contents_list(current):
    """List the lessons under their chapters. Each number is the page number."""
    groups = [("", [])]
    for tag, (n, heading) in current.items():
        if len(current) > len(RECALL) and (tag in STARTS or tag == next(iter(RECALL))):
            groups.append((CHAPTERS[tag.partition("/")[0]], []))
        groups[-1][1].append((n, f'<li value="{n}"><a href="#p{n}">{escape(heading)}</a></li>'))
    parts = []
    for name, items in groups:
        if not items:
            continue
        first, last = items[0][0], items[-1][0]
        listed = "<ol>" + "".join(item for _, item in items) + "</ol>"
        parts.append(listed if not name else f'<details class="chapter"><summary>{name} '
                     f'<span>{first}&ndash;{last}</span></summary>{listed}</details>')
    return "".join(parts)


def bullets(body):
    """Turn each run of paragraphs that start with a bullet into a list."""
    def group(match):
        return '<ul class="points">' + re.sub(r"<p>• (.*?)</p>", r"<li>\1</li>", match[0], flags=re.S) + "</ul>"
    return re.sub(r"<p>• (?:(?!</p>).)*</p>(?:\s*<p>• (?:(?!</p>).)*</p>)*", group, body, flags=re.S)


def export(edition, blocks, current, pages, lessons, out, book=None):
    """Write one edition. The book's equation index resolves references from the review."""
    blocks = list(blocks)
    index = equations.numbers(blocks)
    if not shutil.which("pandoc"):
        raise SystemExit("Install Pandoc to use --pandoc, or omit this flag for the PDF build.")
    source = "\n\n".join(as_latex(b) for page in blocks for b in page)
    result = subprocess.run(
        ["pandoc", "-f", "latex", "-t", "html5", "--math-method=mathml",
         "--wrap=none", "--fail-if-warnings"],
        input=source, encoding="utf8", capture_output=True, cwd=ROOT)
    if result.returncode:
        raise SystemExit(result.stderr)
    html = result.stdout
    expected_math = source.count("$")//2 + source.count(r"\[")
    if html.count("<math ") != expected_math or html.count("<h2") != source.count(r"\subsection{"):
        raise ValueError("Pandoc lost math or headings")
    html, images = re.subn(r'<img src="build/([\w-]+)\.png"[^>]*>', embed, html)
    if images != source.count(r"\includegraphics{"):
        raise ValueError("An image was not embedded")

    style = "\n".join((ROOT / "config" / name).read_text(encoding="utf8")
                      for name in ("reading.css", "themes.css", "hover.css", "contents.css"))
    themes = (ROOT / "config/themes.js").read_text(encoding="utf8")
    hover, search = ((ROOT / "config" / name).read_text(encoding="utf8") for name in ("hover.js", "contents.js"))
    definitions, passages = glossary.load(), links.passages()

    def href(tag):
        return ("" if tag in current else "book.html") + f"#p{pages[tag][0]}"

    def link(tag):
        return f'<a href="{href(tag)}">Page {pages[tag][0]}</a>'

    title = "From memory to attention" if edition == "book" else "Recall sheets"
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             f'<title>{title} | Deep Learning Synthesis</title><script>{themes}</script><style>{style}</style></head>',
             '<body><nav id="contents"><strong>DEEP LEARNING &nbsp; / &nbsp; VOL. II</strong>',
             '<label class="theme-picker" hidden>Theme <select id="reader-theme">'
             '<option value="light">Light</option><option value="dark">Dark mode</option>'
             '<option value="nord">Nord Grey</option><option value="neon">Neon</option>'
             '<option value="system">Match my device</option></select></label>',
             f'<details><summary>{title} &middot; Contents</summary>'
             '<div class="finder" hidden><input id="find-page" type="search" autocomplete="off" '
             'placeholder="Find a topic, e.g. rotary" aria-label="Find a topic in the lessons" '
             'aria-describedby="found" title="Press / to search. Left and right arrows turn lessons.">'
             '<p id="found" role="status"></p></div>',
             contents_list(current), '</details></nav><main>']
    for (tag, (n, _)), body in zip(current.items(), re.split(r"(?=<h1\b)", html)[1:], strict=True):
        parts.append(f'<article id="p{n}"><header>{escape(tag)} <span>{n:02}</span></header>')
        targets = RECALL.get(tag)
        if targets:
            headings = iter(targets)

            def linked(m):
                target = next(headings)
                prefix = "" if target in current else "book.html"
                page = pages[target][0]
                return f'{m[1]}<a href="{prefix}#p{page}">{m[2]}</a></h2>'

            body, count = re.subn(r"(<h2[^>]*>)(.*?)</h2>", linked, body)
            if count != len(targets):
                raise ValueError("Heading count changed on " + tag)
        body = glossary.annotate(body, tag, definitions, link)
        body = links.link_credits(body, tag, lessons.get(tag.partition("-")[0], ()), passages)
        body = equations.mark(body, tag, index)
        body = links.link_text(body, tag, pages, href, book or index)
        parts.append(bullets(body))
        actions = ['<a href="#contents">Contents</a>']
        if tag == "INTRODUCTION":
            actions.append(f'<a href="#p{pages[STARTS[0]][0]}">First lesson</a>')
            actions.append(f'<a href="#p{pages["RECALL/01"][0]}">Recall sheets</a>')
            actions.append(f'<a href="{REPO}docs/references.md">Source index</a>')
        source_tag = tag.partition("-")[0]
        if source_tag in lessons:
            actions.append(f'<a href="{REPO}docs/references.md#{section(source_tag)}">Passage notes</a>')
        for questions, answers in EXERCISES:
            if tag == questions:
                actions.append(f'<a href="#p{pages[answers][0]}">Worked solutions</a>')
            elif tag == answers:
                actions.append(f'<a href="#p{pages[questions][0]}">Questions</a>')
        parts.append('<footer>' + ' &middot; '.join(actions) + '</footer></article>')
    parts.append(f'</main><script>{hover}</script><script>{search}</script></body></html>')
    path = out / (edition + ".html")
    path.write_text("\n".join(parts), encoding="utf8", newline="\n")
    print(path.name, len(current), "sections,", expected_math, "formulas,", images, "figures")

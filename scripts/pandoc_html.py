"""Export the same lesson blocks as self-contained HTML with native MathML."""
import base64
from html import escape
import re
import shutil
import subprocess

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
    data = base64.b64encode((ROOT / "build" / (name+".png")).read_bytes()).decode("ascii")
    alt = {
        "frozen": ("A shared square value matrix W occurs on the three diagonal blocks, with zeros elsewhere. "
                   "After mixing, the first block column is 2W/5, W/5, 2W/5. All nine blocks now contribute."),
        "temperature": ("Cooling from 1 to 0.5 changes weights from (2,1,2)/5 to (4,1,4)/9. "
                        "The read stays at 4 with 6 last, but rises from 5.20 to 5.33 with 9 last."),
        "bias": ("Two queries read three records. Adding a query bias changes the first "
                 "probability row from (2,1,2)/5 to (4,1,4)/9 while both means equal four."),
        "segments": ("Go home takes seven characters including the space or two words, IDs 3 and 4. "
                     "The tables have ten and six rows respectively, each eight features wide."),
        "counts": ("After START, go and home, the counts over go, home and STOP are "
                   "(3,0,0), (1,1,2) and (0,0,1). Divide each row by its own total."),
        "shifted": ("Inputs begin with START and targets end with STOP. The three messages have 3, 2 and "
                    "3 scored positions. Each real query can read only its prefix including itself."),
        "paths2": ("The first fork favors A at 0.60. The four leaves AA, AB, BA and BB have "
                   "probabilities 0.33, 0.27, 0.36 and 0.04. Greedy AA loses to BA."),
        "phasegrid": ("Sixteen positions by eight features. Four cosine-sine pairs turn at 1, 0.1, 0.01 "
                      "and 0.001 radians per position. At position 15 the slowest sine is about 0.015."),
        "stretch": ("Halving the rotation rate moves the score at gap two from minus one to zero. "
                    "The first full return moves from gap four to eight."),
        "groups": ("Four query heads use four, two or one key-value lists. With four tokens and "
                   "two coordinates per key and per value the lists hold 64, 32 or 16 scalars."),
        "patterns": ("Eight causal rows contain 36 pairs. A window of three keeps 21. "
                     "Giving rows three through seven access to key zero raises this to 26."),
        "kernel": ("All three reads start at four. At query one exponential attention gives 4.857, "
                   "the cubic approximation 4.823 and the linear approximation 4.546."),
        "gates": ("ReLU and SiLU with signals of opposite signs. At gate input minus one ReLU is zero "
                  "and the products are minus 0.269 for signal one and plus 0.269 for signal minus one."),
        "tworeads": ("At go the first head weights START and go by one quarter and three quarters. "
                     "The second weights both equally. In units of a their joined read is (1, 0.5, 0, -1)."),
        "offsetmask": ("With two saved positions, the new queries need keys 0 through 2 and 0 through 3. "
                       "The upper-left triangle admits only key 0 and keys 0 through 1 respectively."),
        "contexts": ("Predict home from the prefix, from a masked slot with both neighbors, or from the "
                     "target prefix and a source message. Cross-attention reads source keys and values."),
    }.get(name, name + " diagram")
    return f'<img alt="{escape(alt)}" src="data:image/png;base64,{data}">'


def export(edition, blocks, current, pages, lessons, out):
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
                      for name in ("reading.css", "themes.css"))
    themes = (ROOT / "config/themes.js").read_text(encoding="utf8")
    title = "From memory to attention" if edition == "book" else "Recall sheets"
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             f'<title>{title} | Deep Learning Synthesis</title><style>{style}</style></head>',
             '<body><nav id="contents"><strong>DEEP LEARNING &nbsp; / &nbsp; VOL. II</strong>',
             '<label class="theme-picker" hidden>Theme <select id="reader-theme">'
             '<option value="light">Light</option><option value="dark">Dark mode</option>'
             '<option value="nord">Nord Grey</option><option value="neon">Neon</option>'
             '</select></label>',
             f'<details><summary>{title} &middot; Contents</summary><ol>']
    for tag, (n, heading) in current.items():
        parts.append(f'<li><a href="#p{n}">{escape(heading)}</a></li>')
    parts.append('</ol></details></nav><main>')
    for (tag, (n, _)), body in zip(current.items(), re.split(r"(?=<h1\b)", html)[1:], strict=True):
        parts.append(f'<article id="p{n}"><header>{escape(tag)} <span>{n:02}</span></header>')
        targets = RECALL.get(tag)
        if targets:
            links = iter(targets)

            def linked(m):
                target = next(links)
                prefix = "" if target in current else "book.html"
                page = pages[target][0]
                return f'{m[1]}<a href="{prefix}#p{page}">{m[2]}</a></h2>'

            body, count = re.subn(r"(<h2[^>]*>)(.*?)</h2>", linked, body)
            if count != len(targets):
                raise ValueError("Heading count changed on " + tag)
        parts.append(body)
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
    parts.append(f'</main><script>{themes}</script></body></html>')
    path = out / (edition + ".html")
    path.write_text("\n".join(parts), encoding="utf8", newline="\n")
    print(path.name, len(current), "sections,", expected_math, "formulas,", images, "figures")

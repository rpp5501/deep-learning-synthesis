"""Turn the reading map into public and local PDF links and a passage index."""
import csv
import json
from collections import defaultdict
from html import escape
from pathlib import Path
from typing import NamedTuple

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
EDITION = "main"
REPO = f"https://github.com/rpp5501/deep-learning-synthesis/blob/{EDITION}/"
RAW = f"https://raw.githubusercontent.com/rpp5501/deep-learning-synthesis/{EDITION}/"
BOOKS = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
NAMES = {"bert": "Devlin et al.", "online": "Online", "dao": "Dao et al.", "aggarwal": "Aggarwal", "bishop": "Bishop", "bishop-errata": "Errata",
         "bulte": "Chemnitz et al.", "prince": "Prince", "berlyand-jabin": "Berlyand & Jabin",
         "su": "RoFormer", "vaswani": "Vaswani et al.", "shazeer": "Shazeer", "ainslie": "GQA",
         "rms": "Zhang", "glu": "Shazeer (GLU)", "qkn": "Henry", "chen": "Chen",
         "xiong": "Xiong", "press": "Press", "deepseek": "DeepSeek", "linear": "Linear",
         "longformer": "Beltagy", "davit": "DaViT", "switch": "Fedus et al.", "moe": "MoE",
         "swin": "Liu et al.", "clip": "Radford et al."}
MANIFEST = json.loads((ROOT / "config/lessons.json").read_text(encoding="utf-8"))
PARTS = MANIFEST["parts"]
STARTS = [p["tags"][0] for p in PARTS.values()] + [MANIFEST["assessment"][0]]
EXERCISES = [p["practice"] for p in PARTS.values()] + [MANIFEST["assessment"]]
LABS = [p["lab"] for p in PARTS.values()]
RECALL = {k: v["topics"] for k, v in MANIFEST["review"].items()}
RECALL_SOURCES = {k: v["sources"] for k, v in MANIFEST["review"].items()}


def rows(stem):
    with (ROOT / "knowledge" / (stem + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


PAPERS = {r["id"]: r for r in rows("papers")}


def reading_map():
    lessons = defaultdict(list)
    for part in PARTS:
        for r in rows(part):
            n = int(r["lesson"])
            if not 1 <= n <= len(PARTS[part]["tags"]):
                raise ValueError(f"Unknown lesson {part} {n}")
            lessons[PARTS[part]["tags"][n-1]].append(r)
    expected = [tag for part in PARTS.values() for tag in part["tags"]]
    if len(set(expected)) != len(expected) or set(expected) != set(lessons):
        raise ValueError("Every teaching page needs a unique tag and evidence")
    return {tag: lessons[tag] for tag in expected}


def public_url(r):
    source = r["source"]
    page = r["pdf_page"]
    if source in PAPERS:
        return f"https://arxiv.org/pdf/{PAPERS[source]['version']}#page={page}"
    book = BOOKS[source]
    if "pdf_url" in book:
        return book["pdf_url"] + "#page=" + page
    return book["chapter_urls"][r["chapter"]]


def target(r, available):
    if r["source"] in available:
        return "../sources/" + BOOKS[r["source"]]["filename"], int(r["pdf_page"])
    return public_url(r)


def action(destination):
    """The public interface counts pages from 1. PDF destinations count from 0."""
    if isinstance(destination, int):
        return dict(kind=pdf.LINK_GOTO, page=destination-1, to=pdf.Point(0, 0))
    if isinstance(destination, tuple):
        name, page = destination
        return dict(kind=pdf.LINK_GOTOR, file=name, page=page-1, to=pdf.Point(0, 0))
    if not destination.startswith("https://"):
        raise ValueError(destination)
    return dict(kind=pdf.LINK_URI, uri=destination)


def section(tag):
    return tag.lower().replace("/", "-")


def index_links(lessons, pages, available, folder):
    """Build the public reading guide and an optional browser companion for local PDFs."""
    md = ["# Find the source passage", "",
          "Choose a lesson, then follow a source link. Numbers beside authors are printed "
          "pages. The PDF column counts from the first page of the cited edition. "
          "Some publishers require access or open at the chapter. Use the locator to "
          "find the passage. [Editions](../config/sources.json) · [Papers](../knowledge/papers.csv)", ""]
    html = ['<!doctype html><html lang="en"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>From memory to attention · Source passages</title>',
            '<style>body{font:17px/1.55 system-ui;color:#162f45;max-width:52rem;margin:auto;'
            'padding:2rem}h1,h2{line-height:1.2}h2{margin-top:2.6rem}a{color:#006d68;'
            'text-underline-offset:.15em}li{margin-bottom:1em}span{color:#44576a}'
            'section:target{border-left:3px solid #006d68;padding-left:1rem}</style>',
            '<h1>Find the source passage</h1><p>Open a chapter page or follow an author '
            'link to the source. Book links use your local copies when available. '
            'Paper links open online. The PDF count starts at the first page of the file.</p>']
    for tag, records in lessons.items():
        if tag in STARTS:
            html.append('<nav>' + ' · '.join(
                f'<a href="#{section(t)}">{escape(t.split("/")[0].title())}</a>'
                for t in STARTS[:-1]) + '</nav>')
        number, title = pages[tag]
        key = section(tag)
        md.extend([f"## {key.replace('-', ' ').title()}", "", f"**{number} · {title}**", "",
                   "| Source | PDF | Passage | What to check |", "| --- | ---: | --- | --- |"])
        html.append(f'<section id="{key}"><h2><a href="book-local.pdf#page={number}">'
                    f'{number} · {escape(title)}</a></h2><ul>')
        for r in records:
            name = NAMES[r["source"]] + " " + r["printed_page"]
            locator = r["locator"]
            check = r["check"]
            page = r["pdf_page"]
            idea = r["idea"]
            md.append(f"| [{name}]({public_url(r)}) | {page} | {locator} | **{idea}** · {check} |")
            href = target(r, available)
            if isinstance(href, tuple):
                href = f"{href[0]}#page={href[1]}"
            html.append(f'<li><a href="{escape(href)}">{escape(name)}</a> · '
                        f'{escape(locator)} <span>(PDF {page})</span><br>'
                        f'<strong>{escape(idea)}</strong> · {escape(check)}</li>')
        html.append('</ul></section>')
        md.append("")
    md.extend(["## Books and corrections", ""])
    for book in BOOKS.values():
        md.append(f"- {book['authors']}, [{book['title']}]({book['url']}) · {book['edition']}")
    md.extend(["", "## Papers", ""])
    for paper in PAPERS.values():
        md.append(f"- {paper['authors']}, [{paper['title']}]({paper['url']}) · {paper['version']}")
    (folder / "references.md").write_text("\n".join(md)+"\n", encoding="utf-8", newline="\n")
    if available:
        (folder / "references.html").write_text("\n".join(html)+"\n", encoding="utf-8")


TEAL = (0, .39, .37)


class Copy(NamedTuple):
    """One page of the reader's own book. Drive opens at page 1, a local copy at the page."""
    drive: str
    page: str
    local: str


def footer(page, items):
    """Print the links. A private source also shows its PDF page, linked to a local copy."""
    x, y = 47, 698
    if any(isinstance(dest, Copy) for _, dest in items):
        page.insert_text((x, y+11), "PDF page, on this PC", fontsize=6.6, color=TEAL)
    for label, dest in items:
        size = 9.3
        width = pdf.get_text_length(label, fontname="hebo", fontsize=size)
        if x+width > 468:
            raise ValueError(f"Link overflow on {page.number+1}: {label}")
        page.insert_text((x, y), label, fontsize=size, fontname="hebo", color=TEAL)
        page.draw_line((x, y+2.3), (x+width, y+2.3), color=TEAL, width=.55)
        copy = dest if isinstance(dest, Copy) else None
        page.insert_link(dict(action(copy.drive if copy else dest),
                              **{"from": pdf.Rect(x-3, y-13, x+width+3, y+3.5)}))
        if copy:
            left = x+width - pdf.get_text_length(copy.page, fontname="hebo", fontsize=7.6)
            page.insert_text((left, y+11.5), copy.page, fontsize=7.6, fontname="hebo", color=TEAL)
            if copy.local:
                page.insert_link({"kind": pdf.LINK_URI, "uri": copy.local,
                                  "from": pdf.Rect(left-3, y+4, x+width+3, y+14)})
        x += width+13


def source_items(records, available, *, resolve=None):
    groups = defaultdict(dict)
    for r in records:
        groups[r["source"]][int(r["printed_page"])] = (
            resolve(r) if resolve is not None else target(r, available))
    for name, group in groups.items():
        # Separate targets for each local page. Group identical publisher URLs.
        by_target = defaultdict(list)
        for n in sorted(group):
            by_target[group[n]].append(str(n))
        for i, (dest, numbers) in enumerate(by_target.items()):
            prefix = NAMES[name] + " " if i == 0 else ""
            yield prefix + ", ".join(numbers), dest


def goal_page(lesson, pages, tags, local):
    """Open a lesson in this PDF when it is there, otherwise in the full book."""
    n = pages[lesson][0]
    if len(tags) >= n and tags[n-1] == lesson:
        return n
    return ("book-local.pdf", n) if local else RAW + f"docs/book.pdf#page={n}"


def link_document(doc, tags, pages, lessons, available, resolve=None, equations=None):
    """Use visible labels for every target, including exact pages in another PDF."""
    from scripts.links import link_note, link_pdf, passages  # It reads the source tables defined above.
    local, known = bool(available), passages()
    index = {r["source"] + ":" + r["printed_page"]: r
             for records in lessons.values() for r in records}
    for page, tag in zip(doc, tags, strict=True):
        items, sources = [], []
        # Continuations share the evidence of their opening page.
        tag = tag.partition("-")[0]
        if tag in lessons:
            items.append(("Passage notes", REPO + "docs/references.md#" + section(tag)))
            sources = lessons[tag]
        elif tag == "INTRODUCTION":
            items = [("First lesson", pages[STARTS[0]][0]),
                     ("Recall sheets", pages["RECALL/01"][0]),
                     ("Source index", REPO+"docs/references.md")]
        elif tag in RECALL:
            topics = RECALL[tag]
            headings = [s for b in page.get_text("dict", flags=pdf.TEXTFLAGS_TEXT)["blocks"]
                        for line in b["lines"] for s in line["spans"]
                        if abs(s["size"]-12.2) < .1 and "Bold" in s["font"]]
            for span, lesson in zip(headings, topics, strict=True):
                n = pages[lesson][0]
                dest = goal_page(lesson, pages, tags, local)
                box = pdf.Rect(span["bbox"])
                label = f"p. {n}"
                right = 493
                left = right - pdf.get_text_length(label, fontname="helv", fontsize=9)
                if box.x1+5 > left:
                    raise ValueError(f"Heading overlaps page link on {tag}")
                y = span["origin"][1]
                page.insert_text((left, y), label, fontsize=9, color=TEAL)
                page.draw_line((left, y+2), (right, y+2), color=TEAL, width=.55)
                page.insert_link(dict(action(dest), **{"from": pdf.Rect(box.x0, box.y0, right, box.y1+2)}))
            items = [("Source index", REPO+"docs/references.md")]
            sources = [index[key] for key in RECALL_SOURCES[tag]]
        else:
            for i, pair in enumerate(EXERCISES):
                if tag in pair:
                    practice, answers = pair
                    other = ("Worked solutions", answers) if tag == practice else ("Questions", practice)
                    items = [(other[0], pages[other[1]][0])]
                    if i < len(LABS):
                        items.insert(0, ("Revisit lesson", pages[STARTS[i]][0]))
                        items.append((f"Lab {i+1:02}", REPO+"notebooks/"+LABS[i]+".ipynb"))
                    else:
                        items.append(("Introduction", pages["INTRODUCTION"][0]))
                    break
        # The review and the local copies open lessons in the full book.
        link_pdf(page, tag, pages, lambda goal: goal_page(goal, pages, tags, local), equations)
        if resolve:  # The private copy also links the pages named in the source note.
            sources = sources + link_note(page, known, resolve)
        items.extend(source_items(sources, available, resolve=resolve))
        if not items:
            raise ValueError(f"Missing navigation for {tag}")
        footer(page, items)
    if local:
        # Remote /XYZ coordinates use the other book's bottom-left origin.
        # Fit the whole destination page regardless of its size or crop box.
        for page in doc:
            for link in doc.reload_page(page).get_links():
                if link["kind"] == pdf.LINK_GOTOR:
                    doc.xref_set_key(link["xref"], "A/D", f"[{link['page']} /Fit]")

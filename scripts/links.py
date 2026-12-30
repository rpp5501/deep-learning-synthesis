"""Link written references such as "Attention 07" and "Bishop and Bishop, p. 366".

The lessons stay plain text. A lesson reference opens that lesson, with a preview
in HTML. A cited page opens the exact page of the source whenever its host allows it.
"""
from html import escape
import re

import pymupdf

from scripts import equations
from scripts.references import (BOOKS, LABS, NAMES, PAPERS, REPO, action, public_url,
                                reading_map)

TEAL = (0, .39, .37)
# Skip formulas, headings, existing links and the definition list. Splitting on every
# other tag keeps attributes out of reach.
SKIP = re.compile(r'(<math .*?</math>|<a .*?</a>|<h[12]\b.*?</h[12]>|<summary.*?</summary>'
                  r'|<details class="symbols">.*?</details>|<[^>]+>)', re.S)
AUTHORS = {
    "bishop-errata": r"errata|corrections", "bishop": r"Bishop(?: and Bishop)?", "prince": "Prince",
    "aggarwal": "Aggarwal", "berlyand-jabin": "Berlyand and Jabin", "bulte": "Chemnitz",
    "glu": "Shazeer, GLU Variants", "moe": "Shazeer et al", "shazeer": "Shazeer", "su": "Su et al", "dao": "Dao et al",
    "ainslie": "Ainslie et al", "deepseek": "DeepSeek-AI", "longformer": "Beltagy et al",
    "davit": "Ding et al", "linear": "Katharopoulos et al", "vaswani": "Vaswani et al",
    "chen": "Chen et al", "rms": "Zhang and Sennrich", "qkn": "Henry et al", "xiong": "Xiong et al",
    "press": "Press et al", "bert": "Devlin et al", "online": "Milakov and Gimelshein", "switch": "Fedus et al",
}
AUTHOR = re.compile("|".join(f"(?P<a{i}>{p})" for i, p in enumerate(AUTHORS.values())))
SPAN = r"\d+(?:[-–]\d+)?(?![\d.]*\d)"
PAGES = re.compile(rf"(?<!PDF )\bpp?\. ({SPAN}(?:(?:, and |, | and ){SPAN})*)")


def lessons(pages):
    """Map the written form of each lesson to its tag."""
    return {tag.title().replace("/", " "): tag for tag in pages if re.fullmatch(r"[A-Z]+/\d\d", tag)
            and not tag.startswith(("RECALL", "PRACTICE", "SOLUTIONS"))}


def reference(pages):
    names = "|".join(sorted({name.split()[0] for name in lessons(pages)}))
    return re.compile(rf"\b((?:{names}|Lab) \d\d)\b(?:, Eq\. \((\d+)\))?|\bEq\. \((\d+)\)")


def link_text(body, tag, pages, href, index=None):
    """Link lesson, lab and equation names in one HTML lesson."""
    known, index = lessons(pages), index or {}

    def equation(goal, number, text):
        page = href(goal).partition("#")[0]
        return f'<a class="equation-ref" href="{page}#{equations.anchor(goal, number)}">{text}</a>'

    def link(match):
        if match[1] is None:
            goal = equations.find(index, tag, int(match[3]), tag)
            return equation(goal, match[3], match[0])
        name, number = match[1].split()
        if name == "Lab":
            if not 1 <= int(number) <= len(LABS):
                raise ValueError(f"No {match[0]}")
            return f'<a href="{REPO}notebooks/{LABS[int(number)-1]}.ipynb">{match[0]}</a>'
        target = known.get(match[1])
        if target is None:
            raise ValueError(f"{tag} mentions a missing lesson, {match[1]}")
        if match[2]:
            goal = equations.find(index, target, int(match[2]), tag)
            return equation(goal, match[2], match[0])
        if target == tag.partition("-")[0]:
            return match[0]
        n, title = pages[target]
        return (f'<a class="lesson-ref" href="{href(target)}" data-title="{escape(title)}">'
                f'{match[0]}</a>')

    find = reference(pages)
    pieces = SKIP.split(body)
    pieces[::2] = [find.sub(link, piece) for piece in pieces[::2]]
    return "".join(pieces)


def passages():
    """Reviewed passages by source. They fix the offset between printed and PDF pages."""
    result = {}
    for records in reading_map().values():
        for r in records:
            result.setdefault(r["source"], []).append(r)
    return result


def locate(source, printed, known):
    """Find the physical page from the nearest reviewed passage of the same source."""
    near = min(known[source], key=lambda r: (abs(int(r["printed_page"]) - printed), r["pdf_page"]))
    page = printed + int(near["pdf_page"]) - int(near["printed_page"])
    if source in BOOKS and not 1 <= page <= BOOKS[source]["pages"]:
        raise ValueError(f"{source} has no page {printed}")
    return dict(near, printed_page=str(printed), pdf_page=str(page))


def citations(text, known):
    """Yield the span of every cited page range with its source record."""
    authors = [(m.end(), list(AUTHORS)[int(m.lastgroup[1:])]) for m in AUTHOR.finditer(text)]
    for group in PAGES.finditer(text):
        source = next((name for end, name in reversed(authors) if end <= group.start()), None)
        if source in known:
            for m in re.finditer(SPAN, group[1]):
                start = group.start(1) + m.start()
                printed = int(re.match(r"\d+", m[0])[0])
                yield start, start + len(m[0]), locate(source, printed, known)


def link_credits(body, tag, records, known):
    """Link each printed page number in the source note at the foot of a lesson."""
    details = {}
    for r in records:
        details.setdefault((r["source"], r["printed_page"]), r["locator"])

    def note(match):
        text, out, last = match[2], [], 0
        for start, end, r in citations(text, known):
            where = details.get((r["source"], r["printed_page"]), "")
            label = f'{NAMES[r["source"]]} {r["printed_page"]}'
            out += [text[last:start], f'<a class="source-ref" href="{escape(public_url(r))}" '
                    f'data-source="{r["source"]}" data-page="{r["pdf_page"]}" '
                    f'data-title="{escape(label)}" data-note="{escape(where)}">{text[start:end]}</a>']
            last = end
        return match[1] + "".join(out) + text[last:] + match[3]

    return re.sub(r"(<p><em>)(.*?)(</em></p>)", note, body, flags=re.S)


def link_pdf(page, tag, pages, target, index=None):
    """Make the same lesson and equation names clickable in a portable PDF, across line breaks."""
    known, count = lessons(pages), 0
    words = page.get_text("words", sort=False)
    texts = [word[4] for word in words] + [""]*3

    def cited(i):
        """Read "Eq. (2)" at this word."""
        number = equations.CITED.match(f"{texts[i].lstrip('(')} {texts[i+1]}")
        return int(number[1]) if number and index else None

    i = 0
    while i < len(words) - 1:
        lesson = known.get(re.sub(r"^\W+", "", texts[i]) + " " + re.match(r"\d*", texts[i+1])[0])
        number = cited(i+2) if lesson and texts[i+1].endswith(",") else None if lesson else cited(i)
        span = (2 if lesson else 0) + (2 if number else 0)
        goal = equations.find(index, lesson or tag, number, tag) if number else lesson
        if goal and (number or goal != tag):
            for word in words[i:i+span]:
                box = pymupdf.Rect(word[:4])
                page.draw_line((box.x0, box.y1-1), (box.x1, box.y1-1), color=TEAL, width=.45)
                page.insert_link(dict(action(target(goal)), **{"from": box}))
            count += 1
        i += max(span, 1)
    return count


def link_note(page, known, resolve):
    """Link the page numbers in the small grey source note under a lesson and return their records."""
    chars = [c for block in page.get_text("rawdict", flags=pymupdf.TEXTFLAGS_TEXT)["blocks"]
             for line in block["lines"] for span in line["spans"]
             if abs(span["size"]-8.5) < .1 and span["font"] == "DejaVuSans"
             for c in span["chars"] + [{"c": " ", "bbox": None}]]
    cited = []
    for start, end, r in citations("".join(c["c"] for c in chars), known):
        box, goal = pymupdf.Rect(), resolve(r)
        for c in chars[start:end]:
            box |= pymupdf.Rect(c["bbox"])
        page.draw_line((box.x0, box.y1-1), (box.x1, box.y1-1), color=TEAL, width=.45)
        page.insert_link(dict(action(getattr(goal, "drive", goal)), **{"from": box}))
        cited.append(r)
    return cited

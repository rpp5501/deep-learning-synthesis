"""Add a clickable glossary to a portable PDF.

Clicking a symbol or term opens its entry at the back of the book. Clicking the entry
returns to the first use on the page the reader came from. Entries are grouped by lesson
page, because p, L and T change meaning, and so that the way back is never ambiguous.
"""
from pathlib import Path
import re

import matplotlib
import pymupdf

from scripts.glossary import pdf_symbols, pdf_terms, senses

FONTS = Path(matplotlib.get_data_path()) / "fonts/ttf"
INK, TEAL, GREY, RULE = (.08, .19, .25), (0, .39, .37), (.25, .34, .42), (.75, .85, .83)
LEFT, TEXT, RIGHT = 47, 110, 493
TOP, BOTTOM = 70, 672
SIZE, LEADING, GAP, HEAD = 8.8, 12, 5, 30
FACES = {"": "DejaVuSerif", "b": "DejaVuSans-Bold", "i": "DejaVuSerif-Italic",
         "s": "DejaVuSerif-Italic", "h": "DejaVuSans", "one": "DejaVuSerif-Bold",
         "ell": "STIXGeneral"}
METRICS = {face: pymupdf.Font(fontfile=str(FONTS / (name + ".ttf"))) for face, name in FACES.items()}


def put(page, x, y, text, face="", size=SIZE, color=INK):
    """Print text in one of the book's faces and return its right edge."""
    page.insert_text((x, y), text, fontname="g" + (face or "r"), fontsize=size, color=color,
                     fontfile=str(FONTS / (FACES[face] + ".ttf")))
    return x + METRICS[face].text_length(text, size)


def goto(page, box, number, y):
    page.insert_link({"kind": pymupdf.LINK_GOTO, "from": pymupdf.Rect(box), "page": number,
                      "to": pymupdf.Point(0, max(0, y)), "zoom": 0})


def draw_symbol(page, name, x, y):
    """Set a glossary name such as W_h^V in the book's math faces."""
    name, _, above = name.partition("^")
    letter, _, below = name.partition("_")
    bar, letter = letter.endswith("‾"), letter.rstrip("‾")
    upright = letter.startswith("rm:")

    def run(text, x, y, size, upright=False):
        for char in text:
            face = {"ℓ": "ell", "𝟏": "one", "𝔼": "h"}.get(char, "" if upright or not char.isalpha() else "i")
            x = put(page, x, y, "1" if char == "𝟏" else char, face, size, TEAL)
        return x

    end = run(letter.removeprefix("rm:"), x, y, 10.5, upright)
    if bar:
        page.draw_line((x+1, y-8), (end, y-8), color=TEAL, width=.5)
    small = 7 if len(below) < 9 else 5  # A worded subscript has to clear the definition.
    return max(run(below, end+.4, y+2.4, small), run(above, end+.6, y-4.4, 7))


def wrap(entry, width):
    """Break a definition into lines of styled words. A subscript stays with its letter."""
    words = [[("b", word)] for word in entry["name"].split()]
    texts = entry["text"].split() + ([f'Shape {entry["shape"]}.'] if "shape" in entry else [])
    for text in texts:  # A shape stays on one line.
        parts = re.split(r"\b([A-Za-z])_([a-z])\b", text)
        words.append([(face, t) for face, t in zip(["", "i", "s"]*len(parts), parts) if t])
    lines, x = [[]], 0
    for word in words:
        size = {"s": 6.4, "b": 8.2}
        span = sum(METRICS[f].text_length(t, size.get(f, SIZE)) for f, t in word)
        if x and x + span > width:
            lines.append([])
            x = 0
        for f, t in word:
            lines[-1].append((x, f, t, size.get(f, SIZE)))
            x += METRICS[f].text_length(t, size.get(f, SIZE))
        x += METRICS[""].text_length(" ", SIZE)
    return lines


def uses(page, tag, glossary):
    """Return every place to click, and each entry with its symbol and first use."""
    symbols, words = senses(glossary, tag)
    spots, entries, seen = [], {}, set()
    for name, size, base, box in pdf_symbols(page):
        entry = symbols.get(name)
        if not entry:
            continue
        # Tint the first use in prose and one use in each formula line, as a hint.
        display = min(abs(size-s) for s in (13, 9.1, 6.4)) < .2
        place = (id(entry), round(base/40) if display else None)
        hint = place not in seen and (display or id(entry) not in {p[0] for p in seen})
        if hint:
            seen.add(place)
        spots.append(([box], entry, hint))
        first = entries.setdefault(id(entry), [entry, name, box])
        if box.y0 < first[2].y0 - 2:
            first[1:] = name, box
    for boxes, entry in pdf_terms(page, words):
        spots.append((boxes, entry, True))
        entries.setdefault(id(entry), [entry, "", boxes[0]])
    return spots, sorted(entries.values(), key=lambda e: (round(e[2].y0/16), e[2].x0))


def place(sections):
    """Give every section and entry a page and a height before any link is drawn."""
    number, y, heads, rows = 0, TOP, [], {}
    for n, (tag, entries) in enumerate(sections):
        heights = [len(wrap(e[0], RIGHT-34-TEXT))*LEADING + GAP for e in entries]
        if y > TOP and y + HEAD + sum(heights[:3]) > BOTTOM:
            number, y = number+1, TOP
        heads.append((n, number, y, False))
        y += HEAD
        for (entry, *_), height in zip(entries, heights, strict=True):
            if y + height > BOTTOM:
                number, y = number+1, TOP
                heads.append((n, number, y, True))
                y += HEAD
            rows[n, id(entry)] = number, y
            y += height
        y += 14
    return number + 1, heads, rows


def add(doc, titles, glossary):
    """Append the glossary, link both ways and return the number of entries and pages."""
    first = len(doc)
    sections, clicks = [], []
    for index, tag in enumerate(titles):
        if any(senses(glossary, tag)):
            spots, entries = uses(doc[index], tag, glossary)
            if entries:
                sections.append((tag, entries))
                clicks.append((index, spots))
    if not sections:
        return 0, 0
    count, heads, rows = place(sections)
    size = doc[0].rect
    for i in range(count):
        page = doc.new_page(width=size.width, height=size.height)
        put(page, LEFT, 37, "DEEP LEARNING     /     VOL. II", "b", 8.6, TEAL)
        put(page, RIGHT-METRICS["b"].text_length("GLOSSARY", 8.6), 37, "GLOSSARY", "b", 8.6, TEAL)
        page.draw_line((LEFT, 48.5), (RIGHT, 48.5), color=TEAL, width=1)
        page.draw_line((LEFT, 680), (RIGHT, 680), color=RULE, width=.6)
        put(page, LEFT, 697, "Click an entry to return to where you were reading.", "h", 8.4, GREY)
        put(page, RIGHT-22, 698, str(first+i+1), "b", 9)
    for n, number, y, again in heads:
        tag, _ = sections[n]
        page, index = doc[first+number], clicks[n][0]
        page.draw_rect((LEFT, y, RIGHT, y+20), color=None, fill=(.93, .95, .95))
        x = put(page, LEFT+8, y+13.6, f"Page {index+1}", "b", 9, TEAL)
        title = titles[tag] + (" (continued)" if again else "")
        put(page, x+10, y+13.6, title, "h", 9)
        name = tag.title().replace("/", " ")
        put(page, RIGHT-8-METRICS["h"].text_length(name, 8), y+13.4, name, "h", 8, GREY)
        goto(page, (LEFT, y, RIGHT, y+20), index, 0)
    for n, (tag, entries) in enumerate(sections):
        index, _ = clicks[n]
        for entry, name, box in entries:
            number, y = rows[n, id(entry)]
            page = doc[first+number]
            if name and draw_symbol(page, name, LEFT+8, y+SIZE) > TEXT-4:
                raise ValueError(f"{name} is too wide for the glossary")
            lines = wrap(entry, RIGHT-34-TEXT)
            for i, line in enumerate(lines):
                for x, face, text, size in line:
                    put(page, TEXT+x, y+SIZE+i*LEADING + 1.8*(face == "s"), text, face, size)
            back = f"p. {index+1}"
            x = RIGHT-8-METRICS["h"].text_length(back, 8)
            put(page, x, y+SIZE, back, "h", 8, TEAL)
            page.draw_line((x, y+SIZE+2), (RIGHT-8, y+SIZE+2), color=TEAL, width=.4)
            goto(page, (LEFT, y-2, RIGHT, y+len(lines)*LEADING+1), index, box.y0-120)
    for n, (index, spots) in enumerate(clicks):
        page = doc[index]
        for boxes, entry, hint in spots:
            number, y = rows[n, id(entry)]
            for box in boxes:
                if hint:
                    page.draw_rect(box, color=None, fill=TEAL, fill_opacity=.11, radius=.15)
                goto(page, box, first+number, y-6)
    toc = doc.get_toc()
    toc.append([1, "Glossary", first+1])
    toc += [[2, f"Page {clicks[n][0]+1} · {titles[sections[n][0]]}", first+number+1]
            for n, number, _, again in heads if not again]
    doc.set_toc(toc)
    return len(rows), count

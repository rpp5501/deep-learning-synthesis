"""Attach definitions to the built HTML. scripts/pdf_glossary.py adds them to a PDF.

The lessons stay free of markup. config/glossary.json says what a symbol means on
each page, because p, L and T change meaning from one argument to the next.
Run python -m scripts.glossary for the symbols that still lack a definition.
"""
from collections import Counter
from copy import copy
from html import escape
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import pymupdf

from scripts.references import ROOT

MATHML = "http://www.w3.org/1998/Math/MathML"
ET.register_namespace("", MATHML)
MATH = re.compile(r"<math .*?</math>", re.S)
LIMIT = 110


def load(path=ROOT / "config/glossary.json"):
    return json.loads(path.read_text(encoding="utf8"))


def senses(glossary, tag):
    """Map each symbol and each word on one page to its single meaning there."""
    result = []
    for kind in ("symbols", "terms"):
        found = {}
        for entry in glossary[kind]:
            if tag in entry["in"]:
                for name in entry["match"]:
                    if name in found:
                        raise ValueError(f"{name} has two meanings on {tag}")
                    found[name] = entry
        result.append(found)
    return result


def check(glossary, pages):
    for entry in glossary["symbols"] + glossary["terms"]:
        for text in (entry["name"], entry["text"], entry.get("shape", "")):
            text.encode("latin-1")  # Every face of the PDF glossary has these.
            if len(text) > LIMIT:
                raise ValueError(f"Shorten the definition of {entry['name']}")
        for tag in entry["in"] + [entry["see"]]:
            if tag not in pages:
                raise ValueError(f"{entry['name']} names a missing page {tag}")
    for tag in pages:
        senses(glossary, tag)


def kind(node):
    return node.tag.rpartition("}")[2]


def spell(node):
    """Name a MathML node as the glossary does, for example A_ij or rm:E."""
    if kind(node) == "annotation":
        return ""
    if len(node):
        return "".join(map(spell, node))
    text = (node.text or "").strip()
    upright = (kind(node) == "mi" and node.get("mathvariant") == "normal"
               and re.fullmatch("[A-Za-z]", text))
    return "rm:" + text if upright else text


ROLES = "QKVO"  # W^Q and its companions are names. Other exponents are powers.


def role(node):
    """Return the raised letter that belongs to a name such as W^V."""
    text = spell(node)
    return "^" + text if len(text) == 1 and text in ROLES else ""


def symbols(node):
    """Yield whole symbols. A subscript belongs to its letter, and a prime makes a new one."""
    name = kind(node)
    if name == "annotation":
        return
    if name in ("msub", "msubsup"):
        letter = spell(node[0])
        if len(letter) == 1 and re.match(r"\w", letter):
            yield node, (letter + "_" + spell(node[1]).replace("rm:", "")
                         + (role(node[2]) if name == "msubsup" else ""))
    elif name == "msup" and len(spell(node[0])) == 1 and role(node[1]):
        yield node, spell(node[0]) + role(node[1])
    elif name == "mover":
        yield node, spell(node)
    elif name == "mi" and re.search(r"\w", node.text or ""):
        if len(node.text) == 1:
            yield node, spell(node)
    elif not (name == "msup" and re.search("[′'*]", spell(node[1]))):
        for child in node:
            yield from symbols(child)


def pretty(text):
    return re.sub(r"\b([A-Za-z])_([a-z])\b", r"<i>\1</i><sub>\2</sub>", escape(text))


def annotate(body, tag, glossary, link):
    """Return one lesson with its symbols marked and a list of their definitions."""
    math, words = senses(glossary, tag)
    if not math and not words:
        return body
    shown = {}

    def key(entry):
        return shown[id(entry)][0]

    def remember(entry, label):
        shown.setdefault(id(entry), (f"d{len(shown)+1}", label, entry))

    def mark(match):
        tree = ET.fromstring(match[0])
        before = "".join(tree.itertext())
        for node, name in symbols(tree):
            entry = math.get(name)
            if entry:
                if id(entry) not in shown:
                    label = ET.Element(f"{{{MATHML}}}math")
                    if kind(node) == "msubsup" and "^" not in name:  # Leave the exponent out of the label.
                        ET.SubElement(label, f"{{{MATHML}}}msub").extend(node[:2])
                    else:
                        label.append(copy(node))
                        label[0].tail = None
                    remember(entry, ET.tostring(label, encoding="unicode"))
                node.set("data-def", key(entry))
        if "".join(tree.itertext()) != before:
            raise ValueError("Marking changed a formula")
        return ET.tostring(tree, encoding="unicode")

    def paragraph(match):
        """Mark a word once, outside formulas, links and the source note."""
        if match[0].startswith("<p><em>"):
            return match[0]
        pieces = re.split(r"(<math .*?</math>|<[^>]+>)", match[0], flags=re.S)
        for i in range(0, len(pieces), 2):
            pieces[i] = finder.sub(word, pieces[i]) if finder else pieces[i]
        return "".join(pieces)

    def word(match):
        entry = words[match[0].lower()]
        if id(entry) in shown:
            return match[0]
        remember(entry, escape(entry["name"]))
        return f'<dfn tabindex="0" data-def="{key(entry)}">{match[0]}</dfn>'

    options = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
    finder = re.compile(rf"(?<![\w-])(?:{options})(?![\w-])", re.I) if options else None
    body = re.sub(r"<p>.*?</p>", paragraph, body, flags=re.S)
    body = MATH.sub(mark, body)
    if not shown:
        return body
    rows = "".join(
        f'<div data-key="{name}"{"" if "<math" in label else " class=word"}><dt>{label}</dt><dd><b>{escape(entry["name"])}</b> '
        f'{pretty(entry["text"])}'
        + (f' <span class="shape">{pretty(entry["shape"])}</span>' if "shape" in entry else "")
        + ("" if entry["see"] == tag else f' {link(entry["see"])}') + '</dd></div>'
        for name, label, entry in shown.values())
    return body + ('<details class="symbols"><summary>Symbols and terms on this page</summary>'
                   f'<dl>{rows}</dl></details>')


def glyphs(page):
    """Letters in drawing order with their font, size and baseline."""
    for block in page.get_text("rawdict", flags=pymupdf.TEXTFLAGS_TEXT)["blocks"]:
        for line in block.get("lines", ()):
            for span in line["spans"]:
                for char in span["chars"]:
                    if not char["c"].isspace():
                        yield (char["c"], span["font"], span["size"], char["origin"][1],
                               pymupdf.Rect(char["bbox"]))


def pdf_symbols(page):
    """Rebuild subscripted symbols from the portable renderer's italic glyphs."""
    marks = list(glyphs(page))

    def near(j):
        return j < len(marks) and marks[j][4].x0 < box.x1 + .35*size

    def low(j):
        return (near(j) and marks[j][0] != "√" and marks[j][2] < .8*size
                and marks[j][3] > base + .05*size)

    def raised(j):
        return (near(j) and marks[j][0] in ROLES and "Italic" in marks[j][1]
                and marks[j][3] < base - .2*size and marks[j][2] < .8*size)

    i = 0
    while i < len(marks):
        text, font, size, base, box = marks[i]
        bar = i and marks[i-1][0] == "\u0304"
        i += 1
        if text == "1" and "Bold" in font and "Serif" in font:
            text = "𝟏"
        # An expectation is an upright E, or the double-struck letter of the STIX math font.
        if text == "\ue156" or text == "E" and "Italic" not in font and near(i) and marks[i][0] == "[":
            yield ("rm:E" if text == "E" else "𝔼", size, base,
                   pymupdf.Rect(box.x0, base-.9*size, box.x1, base+.2*size))
            continue
        greek = "\u0370" <= text <= "\u03ff" or text in "ℓ𝟏"
        if not (greek or ("Italic" in font and text.isalpha())):
            continue
        name, above, box = "", "", pymupdf.Rect(box)
        # The renderer draws an exponent before the subscript beneath it.
        if near(i) and marks[i][3] < base - .2*size and marks[i][2] < .8*size and low(i+1):
            above = "^" + marks[i][0] if raised(i) else ""
            box |= marks[i][4] if above else box
            i += 1
        level = marks[i][3] if i < len(marks) else 0
        while low(i) and abs(marks[i][3] - level) < .1:
            name += marks[i][0]
            box |= marks[i][4]
            i += 1
        if not above and raised(i):
            above = "^" + marks[i][0]
            box |= marks[i][4]
            i += 1
        if not (near(i) and marks[i][0] in "′'"):
            yield (text + ("‾" if bar else "") + ("_" + name if name else "") + above,
                   size, base, box)


INK, TEAL = (.08, .19, .25), (0, .38, .36)


def pdf_terms(page, words):
    """Find the first use of each term. A term of several words may cross a line."""
    text = [w for w in page.get_text("words") if 90 < w[1] < 660]
    plain = [w[4].strip(".,;:?()").lower() for w in text]
    longest = max((len(name.split()) for name in words), default=0)
    found, i = set(), 0
    while i < len(text):
        for size in range(longest, 0, -1):
            entry = words.get(" ".join(plain[i:i+size]))
            if entry:
                if id(entry) not in found:
                    found.add(id(entry))
                    yield [pymupdf.Rect(w[:4]) for w in text[i:i+size]], entry
                i += size - 1
                break
        i += 1


def gaps(html, tags, glossary):
    """List symbols without a meaning on every page that has at least one."""
    ignored = set(glossary["ignore"])
    for tag, body in zip(tags, re.findall(r'<article id="p\d+">.*?</article>', html, re.S), strict=True):
        math, _ = senses(glossary, tag)
        used = Counter(name for m in MATH.findall(re.sub(r'<details class="symbols">.*?</details>', "", body))
                       for _, name in symbols(ET.fromstring(m)))
        yield tag, sorted(
            x for x in set(used) - set(math) - ignored if not x.startswith("rm:")), sorted(
            e["name"] for e in {id(e): e for e in math.values()}.values() if not set(e["match"]) & set(used))


if __name__ == "__main__":
    from scripts.build import OUT, contents
    glossary, pages = load(), contents("book")
    check(glossary, pages)
    covered = 0
    for tag, missing, stale in gaps((OUT/"book.html").read_text(encoding="utf8"), pages, glossary):
        ready = bool(senses(glossary, tag)[0])
        covered += ready
        if ready and (missing or stale):
            print(tag, "undefined", missing, "unused", stale)
    print(covered, "of", len(pages), "pages have symbol definitions")

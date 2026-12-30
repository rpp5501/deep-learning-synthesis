"""Definitions must follow the page, and marking must leave the lesson's text alone."""
import re

import pymupdf
import pytest

from scripts import glossary
from scripts.build import contents

M = '<math xmlns="http://www.w3.org/1998/Math/MathML">{}</math>'
A_IJ = "<msub><mi>A</mi><mrow><mi>i</mi><mi>j</mi></mrow></msub>"


def link(tag):
    return f'<a href="#{tag}">see</a>'


def test_live_glossary_names_real_pages_and_one_meaning_each():
    glossary.check(glossary.load(), contents("book"))


def test_same_letter_changes_meaning_between_pages():
    data = glossary.load()
    names = {tag: glossary.senses(data, tag)[0]["p"]["name"]
             for tag in ("ATTENTION/02", "ATTENTION/04", "ATTENTION/09")}
    assert len(set(names.values())) == 3


def test_two_meanings_on_one_page_are_rejected():
    entry = {"match": ["p"], "name": "One", "text": "x", "see": "T", "in": ["T"]}
    with pytest.raises(ValueError, match="two meanings"):
        glossary.senses({"symbols": [entry, dict(entry, name="Two")], "terms": []}, "T")


def test_marks_whole_symbols_and_preserves_text():
    body = "<p>One query and one query. " + M.format(A_IJ + "<mo>=</mo><mi>A</mi>") + "</p>"
    html = glossary.annotate(body, "ATTENTION/02", glossary.load(), link)
    lesson, notes = html.split('<details class="symbols">')
    assert re.sub("<[^>]+>", "", lesson) == re.sub("<[^>]+>", "", body)
    assert lesson.count("<dfn") == 1
    assert re.search(r'<msub data-def="(\w+)"><mi>A</mi><mrow><mi>i</mi>', lesson)
    assert "One attention weight" in notes and "Attention weights" in notes


def test_primed_and_unknown_symbols_stay_unmarked():
    prime = "<msup><mi>S</mi><mo>′</mo></msup><msub><mi>Q</mi><mi>z</mi></msub>"
    body = "<p>" + M.format(prime) + "</p>"
    assert glossary.annotate(body, "ATTENTION/10", glossary.load(), link) == body


def test_uncovered_page_is_unchanged():
    body = "<p>query " + M.format("<mi>Q</mi>") + "</p>"
    assert glossary.annotate(body, "INTRODUCTION", glossary.load(), link) == body


def test_pdf_reads_subscript_drawn_after_an_exponent():
    def mark(c, size, base, x):
        return c, "DejaVuSerif-Italic", size, base, pymupdf.Rect(x, base-size, x+6, base)
    marks = [mark("K", 13, 100, 10), mark("⊤", 9.1, 95, 18), mark("c", 9.1, 104, 16),
             mark("Q", 13, 100, 30), mark("x", 13, 100, 60)]
    original, glossary.glyphs = glossary.glyphs, lambda page: iter(marks)
    try:
        assert [s[0] for s in glossary.pdf_symbols(None)] == ["K_c", "Q", "x"]
    finally:
        glossary.glyphs = original


def test_pdf_reads_both_expectation_signs():
    def mark(c, font, x):
        return c, font, 13, 100, pymupdf.Rect(x, 87, x+8, 100)
    marks = [mark("E", "DejaVuSerif", 10), mark("[", "DejaVuSerif", 18), mark("E", "DejaVuSerif", 60),
             mark("x", "DejaVuSerif", 68), mark("\ue156", "STIXNonUnicode-Italic", 90)]
    original, glossary.glyphs = glossary.glyphs, lambda page: iter(marks)
    try:
        assert [s[0] for s in glossary.pdf_symbols(None)] == ["rm:E", "𝔼"]
    finally:
        glossary.glyphs = original


def test_pdf_terms_prefer_the_longest_name_and_cross_lines():
    with pymupdf.open() as doc:
        page = doc.new_page(width=540, height=720)
        page.insert_text((60, 200), "A forget gate, then teacher")
        page.insert_text((60, 220), "forcing. Another gate and a forget gate.")
        words = {"gate": {"name": "g"}, "forget gate": {"name": "f"}, "teacher forcing": {"name": "t"}}
        found = [(entry["name"], len(boxes)) for boxes, entry in glossary.pdf_terms(page, words)]
    assert found == [("f", 2), ("t", 2), ("g", 1)]

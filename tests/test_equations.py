"""Equation numbers must be stable, unique and reachable from written references."""
import re

import pymupdf
import pytest

from scripts import equations, links
from scripts.build import contents, read_pages

PAGES = contents("book")
INDEX = equations.numbers(read_pages("book"))


def link(text, tag="ATTENTION/03"):
    return links.link_text(f"<p>{text}</p>", tag, PAGES, lambda t: f"#p{PAGES[t][0]}", INDEX)


def test_every_displayed_equation_gets_one_address():
    names = [equations.anchor(tag, n) for tag, found in INDEX.items() for n in found]
    shown = sum(b.lstrip().startswith(r"\[") for page in read_pages("book") for b in page)
    assert list(INDEX) == list(PAGES) and len(names) == len(set(names)) == shown


def test_numbers_continue_on_extra_pages_and_restart_with_the_next_lesson():
    assert INDEX["ATTENTION/03-2"].start == INDEX["ATTENTION/03"].stop
    assert INDEX["ATTENTION/04"].start == 1


def test_references_reach_the_page_that_holds_the_equation():
    last = INDEX["ATTENTION/03-3"][-1]
    assert f'href="#eq-attention-03-{last}">Eq. ({last})</a>' in link(f"See Eq. ({last}).")
    assert 'href="#eq-attention-02-1">Attention 02, Eq. (1)</a>' in link("See Attention 02, Eq. (1).")
    with pytest.raises(ValueError, match="missing equation"):
        link("See Attention 02, Eq. (40).")


def test_book_citations_are_not_our_equations():
    assert "<a" not in link("Bishop and Bishop, Eq. 12.14, p. 366.")


def test_pdf_references_become_links():
    last = INDEX["ATTENTION/03-3"][-1]
    with pymupdf.open() as doc:
        page = doc.new_page(width=540, height=720)
        page.insert_text((60, 200), f"By Eq. ({last}) and Attention 02, Eq. (1), as in Bishop, Eq. 12.14.")
        for _ in range(8):
            doc.new_page()
        found = []
        count = links.link_pdf(doc[0], "ATTENTION/03", PAGES,
                               lambda tag: found.append(tag) or PAGES[tag][0], INDEX)
    assert count == 2 and set(found) == {"ATTENTION/03-3", "ATTENTION/02"}

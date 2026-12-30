"""Every symbol must open its own entry, and the entry must lead back to it."""
import pymupdf
import pytest

from scripts import glossary, pdf_glossary
from scripts.build import contents

DATA = glossary.load()


@pytest.fixture(scope="module")
def book():
    with pymupdf.open() as doc:
        for text in ("One query reads", "A query and a causal mask", "No terms"):
            doc.new_page(width=540, height=720).insert_text((60, 300), text, fontsize=10.5)
        titles = {"ATTENTION/03": "First", "ATTENTION/05": "Second", "INTRODUCTION": "Third"}
        doc.set_toc([[1, title, n] for n, title in enumerate(titles.values(), 1)])
        entries, extra = pdf_glossary.add(doc, titles, DATA)
        data = doc.tobytes()
    assert (entries, extra) == (3, 1)
    with pymupdf.open(stream=data) as doc:
        yield doc


def test_symbols_lead_to_their_entry_and_back(book):
    for index in (0, 1):
        page = book[index]
        links = page.get_links()
        assert links and all(link["page"] == 3 for link in links)
        for link in links:
            y = link["to"].y + 6
            back = [b for b in book[3].get_links() if abs(b["from"].y0 + 2 - y) < 1]
            assert [b["page"] for b in back] == [index]
            assert 0 < back[0]["to"].y < 300
    assert not book[2].get_links()


def test_terms_of_several_words_link_every_word(book):
    assert len(book[1].get_links()) == 3


def test_lessons_keep_their_text_and_the_contents_list_the_glossary(book):
    assert book[0].get_text().split() == ["One", "query", "reads"]
    toc = book.get_toc()
    assert [row[1:] for row in toc[:3]] == [["First", 1], ["Second", 2], ["Third", 3]]
    assert toc[3] == [1, "Glossary", 4] and len(toc) == 6


def test_every_definition_and_symbol_fits():
    width = pdf_glossary.RIGHT - 34 - pdf_glossary.TEXT
    with pymupdf.open() as doc:
        page = doc.new_page()
        for entry in DATA["symbols"] + DATA["terms"]:
            for line in pdf_glossary.wrap(entry, width):
                x, face, text, size = line[-1]
                assert x + pdf_glossary.METRICS[face].text_length(text, size) <= width + 1
        for entry in DATA["symbols"]:
            for name in entry["match"]:
                assert pdf_glossary.draw_symbol(page, name, 0, 50) < pdf_glossary.TEXT-pdf_glossary.LEFT-12, name
    assert set(contents("book"))

"""Written references must reach the right lesson and the right physical page."""
import json
import re

import pymupdf
import pytest

from scripts import links
from scripts.build import contents
from scripts.compact import own_copy, private_credits, reading_copies
from scripts.references import BOOKS, link_document, reading_map

PAGES = contents("book")
KNOWN = links.passages()


def test_lesson_names_link_once_and_leave_formulas_headings_and_links_alone():
    body = ('<h2>Attention 07</h2><p>See Attention 07, <a href="#x">Attention 02</a> '
            'and <math display="inline"><mtext>Attention 03</mtext></math> in Lab 01.</p>')
    html = links.link_text(body, "BLOCKS/01", PAGES, lambda tag: f"#p{PAGES[tag][0]}")
    assert html.count('class="lesson-ref"') == 1
    assert f'href="#p{PAGES["ATTENTION/07"][0]}"' in html
    assert "notebooks/01-attention.ipynb" in html
    assert re.sub("<[^>]+>", "", html) == re.sub("<[^>]+>", "", body)


def test_missing_lesson_is_an_error():
    with pytest.raises(ValueError, match="missing lesson"):
        links.link_text("<p>Attention 77</p>", "BLOCKS/01", PAGES, str)


@pytest.mark.parametrize("text, expected", [
    ("Bishop and Bishop, pp. 366 and 403-404, Eq. 12.14.", [("bishop", "382"), ("bishop", "419")]),
    ("Prince, p. 239, problem 12.4. Aggarwal, p. 485.", [("prince", "253"), ("aggarwal", "499")]),
    ("Bishop and Bishop, p. 229, Eqs. 7.58-60.", [("bishop", "246")]),
    ("Bishop and Bishop, p. 404. Official corrections, p. 5.", [("bishop", "420"), ("bishop-errata", "5")]),
    ("Chemnitz et al., printed p. 98, PDF p. 111.", [("bulte", "111")]),
])
def test_citations_use_physical_pages(text, expected):
    assert [(r["source"], r["pdf_page"]) for *_, r in links.citations(text, KNOWN)] == expected


def test_every_reviewed_passage_keeps_its_own_page():
    for records in reading_map().values():
        for r in records:
            assert links.locate(r["source"], int(r["printed_page"]), KNOWN)["pdf_page"] == r["pdf_page"]


def test_private_links_need_ids_and_stay_out_of_the_public_page():
    public = '<a class="source-ref" href="https://x.org" data-source="bishop" data-page="382" data-title="b">366</a>'
    assert "drive.google.com" not in private_credits(public, {})
    assert "/d/example_file/view#page=382" in private_credits(public, {"bishop": "example_file"})


def test_local_copies_are_absolute_file_links(tmp_path, monkeypatch):
    monkeypatch.setattr("scripts.compact.ROOT", tmp_path)
    (tmp_path / "private").mkdir()
    (tmp_path / "private/local-sources.txt").write_text("file:///C:/books/\n")
    ids = {key: "id-" + key for key in BOOKS}
    assert reading_copies(ids)["id-bishop"]["file"] == "file:///C:/books/bishop.pdf"
    json.dumps(reading_copies(ids))


def footed(resolve):
    with pymupdf.open() as doc:
        page = doc.new_page(width=540, height=720)
        page.insert_text((60, 200), "One query reads", fontsize=10.5)
        link_document(doc, ["ATTENTION/03"], PAGES, reading_map(), set(), resolve)
        data = doc.tobytes()  # Links are readable after a save.
    with pymupdf.open(stream=data) as doc:
        return doc[0].get_text(), [doc.xref_object(link["xref"]) for link in doc[0].get_links()]


def test_private_footer_opens_drive_and_prints_the_page_to_enter(tmp_path, monkeypatch):
    monkeypatch.setattr("scripts.compact.ROOT", tmp_path)
    (tmp_path / "private").mkdir()
    (tmp_path / "private/local-sources.txt").write_text("file:///C:/books/")
    text, found = footed(own_copy({key: "id-" + key for key in BOOKS}))
    assert "Bishop 366" in text and "382" in text
    assert sum("/d/id-bishop/view#page=382)" in link for link in found) == 1
    assert sum("(file:///C:/books/bishop.pdf#page=382)" in link for link in found) == 1
    assert not any("doi.org" in link or "udlbook" in link for link in found)


def test_public_footer_holds_no_private_address():
    text, found = footed(None)
    assert found and "382" not in text
    assert not any("drive.google" in link or "file:" in link for link in found)

"""Check the published PDFs without requiring any source books."""
from pathlib import Path

import pymupdf as pdf
import pytest

from scripts.build import contents
from scripts.references import (BOOKS, RECALL, REPO, index_links, link_document, public_url,
                                reading_map, section, target)

ROOT = Path(__file__).resolve().parents[1]
LESSONS = reading_map()
PAGES = contents("book")


def test_index_matches_sources(tmp_path):
    index_links(LESSONS, PAGES, set(BOOKS), tmp_path)
    assert (tmp_path / "references.md").read_bytes() == (ROOT / "docs/references.md").read_bytes()
    html = (tmp_path / "references.html").read_text(encoding="utf-8")
    for records in LESSONS.values():
        for r in records:
            dest = target(r, BOOKS)
            assert target(r, set()) == public_url(r)
            if r["source"] in BOOKS:
                path, n = dest
                assert path == "../sources/" + BOOKS[r["source"]]["filename"]
                assert n == int(r["pdf_page"])
                assert f'href="{path}#page={n}"' in html
            else:
                assert dest.endswith("#page=" + r["pdf_page"])


@pytest.mark.parametrize("tag, expected", [
    ("ROUTING/07", {"bishop": [378], "aggarwal": [454, 499]}),
    ("ROUTING/08", {"prince": [227, 238], "aggarwal": [454, 499]}),
    ("ATTENTION/03", {"prince": [222, 224, 226, 228], "bishop": [382]}),
    ("BLOCKS/12-2", {"prince": [224], "bishop": [382, 420, 422]}),
    ("INFERENCE/08", {"prince": [252, 253]}),
    ("INFERENCE/09", {"aggarwal": [232, 233, 499]}),
    ("STABILITY/01", {"prince": [227], "bishop": [388, 389]}),
    ("STABILITY/05", {"aggarwal": [298]}),
    ("STABILITY/06", {"aggarwal": [297, 298, 320]}),
    ("STABILITY/08", {"bishop": [420, 421]}),
    ("DECODER/02", {"prince": [230], "bishop": [385, 386, 399]}),
    ("DECODER/03", {"aggarwal": [457, 458, 499]}),
    ("DECODER/04", {"prince": [250]}),
    ("BLOCKS/12-3", {"prince": [224], "bishop": [382, 420, 422]}),
])
def test_local_page_number_round_trip(tmp_path, tag, expected):
    output = tmp_path / "local.pdf"
    with pdf.open() as doc:
        doc.new_page(width=540, height=720)
        link_document(doc, [tag], PAGES, LESSONS, set(BOOKS))
        doc.save(output)
    with pdf.open(output) as doc:
        links = [l for l in doc[0].get_links() if l["kind"] == pdf.LINK_GOTOR]
        assert all("/Fit" in doc.xref_get_key(l["xref"], "A/D")[1] for l in links)
        assert {(link["file"], link["page"]) for link in links} == {
            (f"../sources/{book}.pdf", page - 1)
            for book, pages in expected.items() for page in pages}


@pytest.mark.parametrize("edition", ["book", "review"])
def test_public_links(edition):
    current = contents(edition)
    with pdf.open(ROOT / "docs" / (edition + ".pdf")) as doc:
        assert len(doc) == len(current)
        assert doc.get_toc() == [[1, title, n] for n, title in current.values()]
        if edition == "book":
            assert current["INTRODUCTION"][0] == 1
            assert {link["page"] + 1 for link in doc[0].get_links()
                    if link["kind"] == pdf.LINK_GOTO} == {
                        current["ATTENTION/01"][0], current["RECALL/01"][0]}
        for page, tag in zip(doc, current, strict=True):
            links = page.get_links()
            assert links, tag
            for i, link in enumerate(links):
                rect = link["from"]
                assert page.rect.contains(rect)
                assert not any(rect.intersects(other["from"]) for other in links[:i])
                if link["kind"] == pdf.LINK_GOTO:
                    assert 0 <= link["page"] < len(doc)
                else:
                    assert link["kind"] == pdf.LINK_URI
                    assert link["uri"].startswith("https://")
            urls = {link.get("uri") for link in links}
            if tag in LESSONS:
                assert REPO + "docs/references.md#" + section(tag) in urls
                assert {public_url(r) for r in LESSONS[tag]} <= urls
            if tag in RECALL:
                for lesson in RECALL[tag]:
                    n = PAGES[lesson][0]
                    if edition == "book":
                        assert n-1 in {link.get("page") for link in links}
                    else:
                        assert any(u and u.endswith(f"book.pdf#page={n}") for u in urls)

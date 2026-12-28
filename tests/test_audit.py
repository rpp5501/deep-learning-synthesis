import pytest

from scripts.audit import check_reading_map, validate
from scripts.build import contents, read_pages
from scripts.references import MANIFEST, PARTS, ROOT, reading_map, rows


def test_inventory_is_a_separate_checklist():
    records, pages = rows("coverage"), contents("book")
    assert validate(records, pages)["extended"] > 0
    with pytest.raises(ValueError, match="Missing items"):
        validate(records[1:], pages)
    with pytest.raises(ValueError, match="Duplicate"):
        validate(records + records[:1], pages)
    for field, bad in (("destination", "MISSING"), ("status", "linked"),
                       ("assessment", ""), ("pdf_page", "1")):
        with pytest.raises(ValueError):
            validate([dict(records[0], **{field: bad}), *records[1:]], pages)


def test_manuscript_and_manifest_agree():
    book, review = contents("book"), contents("review")
    assert list(review) == list(MANIFEST["review"])
    assert list(read_pages("book"))[-len(review):] == list(read_pages("review"))
    topics = reading_map()
    assert [t for t in book if t in topics] == list(topics)
    for part in PARTS.values():
        assert (ROOT / "notebooks" / (part["lab"] + ".ipynb")).is_file()
        questions, answers = part["practice"]
        assert book[questions][0] + 1 == book[answers][0]
    declared = [name for names in MANIFEST["figures"].values() for name in names]
    used = {block[7:-1] for page in read_pages("book") for block in page
            if block.startswith(r"\chart{")}
    assert set(declared) == used
    assert len(declared) == len(used)


def test_reading_map_counts():
    text = (ROOT / "knowledge/README.md").read_text(encoding="utf8")
    check_reading_map(text)
    with pytest.raises(ValueError, match="coverage count for partial"):
        check_reading_map(text.replace("| Partial | ", "| Partial | 999"))
    with pytest.raises(ValueError, match="passage total"):
        check_reading_map(text.replace("source entries", "extra source entries"))
    with pytest.raises(ValueError, match="passage table"):
        check_reading_map(text.replace("(tiles.csv)", "(missing.csv)"))

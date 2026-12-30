import json

import pytest

from scripts import source_review
from scripts.source_review import (DEFINITIONS, PRESENTATION, ROOT, check_pages, check_review,
                                   digest, fingerprint, inputs, pending)


def ledger():
    return json.loads((ROOT / "knowledge/source-review.json").read_text(encoding="utf8"))


def test_rendered_review_required():
    record = ledger()
    check_review(record)
    with pytest.raises(ValueError, match="Stale"):
        check_review(dict(record, inputs="old"))
    with pytest.raises(ValueError, match="chapter review"):
        check_review(dict(record, parts={}))
    record["parts"]["attention"]["status"] = "pending"
    with pytest.raises(ValueError, match="evidence"):
        check_review(record)


def test_review_covers_claims_and_labs_but_not_the_renderers():
    names = inputs()
    assert {"volumes/02-transformers/attention.tex", "exercises/attention.tex", "figures/widgets.py",
            "knowledge/attention.csv", "scripts/tiled.py", "notebooks/01-attention.ipynb"} <= names
    assert not names & PRESENTATION and DEFINITIONS not in names
    assert all((ROOT / name).is_file() for name in PRESENTATION)
    # A lab may only import reviewed code.
    for lab in (ROOT / "notebooks").glob("*.ipynb"):
        text = lab.read_text(encoding="utf8")
        assert not [n for n in PRESENTATION if "from " + n[:-3].replace("/", ".") + " " in text]


def test_changed_offset_makes_the_review_stale(monkeypatch):
    before = fingerprint()
    monkeypatch.setitem(source_review.OFFSETS, "prince", {"12": 15})
    assert fingerprint() != before


def test_definitions_stay_open_until_compared():
    entry = {"status": "compared with sources", "inputs": digest([DEFINITIONS])}
    assert pending({"definitions": entry}) == ""
    assert "changed" in pending({"definitions": dict(entry, inputs="old")})
    assert "not been compared" in pending({"definitions": dict(entry, status="pending")})
    assert "papers" in pending({"definitions": dict(entry, status="compared with books")})
    assert "unknown" in pending({"definitions": dict(entry, status="done")})


def test_page_offset_depends_on_chapter():
    row = dict(source="aggarwal", chapter="8", printed_page="281", pdf_page="295")
    with pytest.raises(ValueError, match="rendered page"):
        check_pages([row])
    check_pages([dict(row, pdf_page="297")])

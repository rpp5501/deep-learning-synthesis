import json

import pytest

from scripts.source_review import ROOT, check_pages, check_review


def test_rendered_review_required():
    record = json.loads((ROOT / "knowledge/source-review.json").read_text(encoding="utf8"))
    check_review(record)
    with pytest.raises(ValueError, match="Stale"):
        check_review(dict(record, inputs="old"))
    with pytest.raises(ValueError, match="chapter review"):
        check_review(dict(record, parts={}))
    record["parts"]["attention"]["status"] = "pending"
    with pytest.raises(ValueError, match="evidence"):
        check_review(record)


def test_page_offset_depends_on_chapter():
    row = dict(source="aggarwal", chapter="8", printed_page="281", pdf_page="295")
    with pytest.raises(ValueError, match="rendered page"):
        check_pages([row])
    check_pages([dict(row, pdf_page="297")])

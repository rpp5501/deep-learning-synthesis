import csv
import hashlib
import json
from pathlib import Path

import pymupdf

from scripts.sources import verify

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))


def rows(name):
    with (ROOT / "knowledge" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_chapter_inventory():
    chapters = rows("chapters.csv")
    assert {row["source"] for row in chapters} == {k for k,v in MANIFEST.items() if v["chapters"]}
    for source, spec in MANIFEST.items():
        group = [row for row in chapters if row["source"] == source]
        assert [int(row["chapter"]) for row in group] == list(range(1, spec["chapters"] + 1))
        previous = 0
        for row in group:
            start, end = int(row["pdf_first"]), int(row["pdf_last"])
            assert previous < start <= end <= spec["pages"]
            assert row["primary_volume"] in {"1","2","3","4"}
            previous = end


def test_lesson_anchors_and_corrections():
    chapters = {(c["source"], c["chapter"]): c for c in rows("chapters.csv")}
    papers = {p["id"]: int(p["pages"]) for p in rows("papers.csv")}
    pages = {name: spec["pages"] for name, spec in MANIFEST.items()} | papers
    anchors = []
    for lesson in json.loads((ROOT / "config/lessons.json").read_text())["parts"]:
        evidence = rows(lesson + ".csv")
        assert evidence
        anchors.extend(evidence)
    assert {a["source"] for a in anchors} == set(pages)
    for a in anchors:
        assert None not in a and a["check"] and a["locator"] and a["printed_page"]
        page = int(a["pdf_page"])
        assert 1 <= page <= pages[a["source"]]
        if a["chapter"]:
            c = chapters[a["source"], a["chapter"]]
            assert int(c["pdf_first"]) <= page <= int(c["pdf_last"])
            assert c["status"] == "pilot excerpt"
    corrections = json.loads((ROOT / "config/errata.json").read_text(encoding="utf-8"))
    for item in corrections:
        assert 1 <= item["pdf_page"] <= MANIFEST[item["source"]]["pages"]
        if item["status"] == "official":
            assert 1 <= item["reference_page"] <= MANIFEST[item["reference"]]["pages"]
        else:
            assert item["status"] == "editorial conjecture"


def test_wrong_or_missing_pdf(tmp_path):
    spec = MANIFEST["prince"]
    assert verify(tmp_path, spec) == "missing"
    (tmp_path / spec["filename"]).write_bytes(b"different edition")
    assert verify(tmp_path, spec) == "different file or edition"


def test_optional_private_pins(tmp_path):
    spec = {"filename": "sample.pdf", "pages": 1}
    path = tmp_path / spec["filename"]
    with pymupdf.open() as pdf:
        pdf.new_page()
        pdf.save(path)
    assert verify(tmp_path, spec) == "page count only"
    assert verify(tmp_path, dict(spec, pages=2)) == "page count mismatch"
    pins = tmp_path / "pins.json"
    pins.write_text(json.dumps({"sample": "0" * 64}), encoding="utf-8")
    assert verify(tmp_path, spec) == "different file or edition"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    pins.write_text(json.dumps({"sample": digest}), encoding="utf-8")
    assert verify(tmp_path, spec) == "verified"

"""Reject missing or stale rendered-source reviews without publishing private files."""
import hashlib
import json
from datetime import date

from scripts.references import BOOKS, PARTS, ROOT, reading_map, rows

# Independently checked physical minus printed offsets, by edition and chapter.
OFFSETS = {
    "prince": {"12": 14}, "bishop": {"7": 17, "12": 16},
    "aggarwal": {"6": 16, "8": 16, "12": 14},
    "berlyand-jabin": {"11": 9, "": 9}, "bulte": {"3": 13},
    "bishop-errata": {"": 0},
}


def check_pages(records):
    for row in records:
        key = row["source"]
        if key not in BOOKS:
            continue
        offset = OFFSETS.get(key, {}).get(row["chapter"])
        if int(row["pdf_page"]) - int(row["printed_page"]) != offset:
            raise ValueError(f"Check rendered page for {key} p. {row['printed_page']}")


def fingerprint():
    """Bind the dated review to public inputs only, independent of OS newlines."""
    files = {ROOT / name for name in ("book.tex", "review.tex", "knowledge/compact-notes.txt")}
    for pattern in ("volumes/**/*.tex", "exercises/*.tex", "knowledge/*.csv",
                    "config/*.json", "config/*.tex", "config/notation.yaml", "figures/*.py",
                    "notebooks/*.ipynb", "scripts/*.py"):
        files.update(ROOT.glob(pattern))
    digest = hashlib.sha256()
    for name in sorted(p.relative_to(ROOT).as_posix() for p in files):
        digest.update(name.encode() + b"\0")
        digest.update((ROOT / name).read_text(encoding="utf8").encode() + b"\0")
    return digest.hexdigest()


def check_review(review):
    records = [r for group in reading_map().values() for r in group]
    check_pages(records + rows("coverage"))
    if set(review["parts"]) != set(PARTS):
        raise ValueError("Missing or obsolete chapter review")
    for part, entry in review["parts"].items():
        date.fromisoformat(entry["date"])
        audit = ROOT / "audits" / entry["audit"]
        if (entry["status"] != "rendered and errata checked" or
                entry["records"] != len(rows(part)) or not audit.is_file() or
                not entry["heading"].strip() or
                "## " + entry["heading"] not in audit.read_text(encoding="utf8").splitlines()):
            raise ValueError(f"Missing rendered review evidence for {part}")
    if not (ROOT / "audits" / review["papers"]).is_file():
        raise ValueError("Missing paper review")
    if review["inputs"] != fingerprint():
        raise ValueError("Stale source review. Recheck changed passages and errata. See knowledge/README.md.")


if __name__ == "__main__":
    print("Public inputs", fingerprint(), flush=True)
    check_review(json.loads((ROOT / "knowledge/source-review.json").read_text(encoding="utf8")))
    print(f"Current rendered review records for {len(PARTS)} parts")

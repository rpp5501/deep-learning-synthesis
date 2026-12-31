"""Reject missing or stale rendered-source reviews without publishing private files."""
import hashlib
import json
from datetime import date

from scripts.references import BOOKS, PARTS, ROOT, reading_map, rows

# Independently checked physical minus printed offsets, by edition and chapter.
OFFSETS = {
    "prince": {"12": 14, "13": 14}, "bishop": {"7": 17, "12": 16, "13": 16},
    "aggarwal": {"6": 16, "8": 16, "9": 16, "10": 16, "12": 14},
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


# These files decide how the book looks and links. Tests and navigation checks cover them.
# Any other listed file, including a new script, counts as reviewed content.
PRESENTATION = {f"scripts/{name}.py" for name in (
    "audit", "build", "check_navigation", "compact", "equations", "glossary", "links",
    "pandoc_html", "pdf_glossary", "references", "run_lab", "source_review", "sources")} | {"config/style.tex"}
DEFINITIONS = "config/glossary.json"


def digest(names):
    """Hash public files, independent of OS newlines."""
    result = hashlib.sha256()
    for name in sorted(names):
        result.update(name.encode() + b"\0")
        result.update((ROOT / name).read_text(encoding="utf8").encode() + b"\0")
    return result.hexdigest()


def inputs():
    """List the public files whose claims were compared with the sources."""
    files = {ROOT / name for name in ("book.tex", "review.tex", "knowledge/compact-notes.txt")}
    for pattern in ("volumes/**/*.tex", "exercises/*.tex", "knowledge/*.csv",
                    "config/*.json", "config/*.tex", "config/notation.yaml", "figures/*.py",
                    "notebooks/*.ipynb", "scripts/*.py"):
        files.update(ROOT.glob(pattern))
    return {p.relative_to(ROOT).as_posix() for p in files} - PRESENTATION - {DEFINITIONS}


def fingerprint():
    """Bind the dated review to those files and to the checked page offsets."""
    offsets = json.dumps(OFFSETS, sort_keys=True)
    return hashlib.sha256((digest(inputs()) + offsets).encode()).hexdigest()


def pending(review):
    """Name evidence that is still missing. The manuscript's review does not cover it."""
    entry = review["definitions"]
    if entry["status"] == "pending":
        return "The definitions have not been compared with the sources."
    if entry["inputs"] != digest([DEFINITIONS]):
        return "The definitions changed after their comparison with the sources."
    if entry["status"] == "compared with books":
        return "The definitions match the cited book pages. The cited papers still need rendered pages."
    return "" if entry["status"] == "compared with sources" else "The definitions have an unknown status."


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
    print("Public inputs", fingerprint(), "Definitions", digest([DEFINITIONS]), flush=True)
    ledger = json.loads((ROOT / "knowledge/source-review.json").read_text(encoding="utf8"))
    check_review(ledger)
    print(f"Current rendered review records for {len(PARTS)} parts")
    if pending(ledger):
        raise SystemExit("Pending: " + pending(ledger))

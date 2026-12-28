"""Validate the source-first inventory against its declared scope and print its gaps."""
import argparse
import re
from collections import Counter

from scripts.build import contents
from scripts.references import BOOKS, PARTS, ROOT, rows

# Independently counted endpoints. Dropping a CSV row must fail even when the
# corresponding lesson and every other citation still render correctly.
BANKS = {
    ("prince", "12", "exercise"): 10,
    ("prince", "12", "figure"): 19,
    ("prince", "12", "equation"): 20,
    ("bishop", "12", "exercise"): 16,
    ("aggarwal", "8", "exercise"): 12,
    ("aggarwal", "12", "exercise"): 13,
}
OTHER = {
    ("berlyand-jabin", "11", "definition", "11.6.1"),
    ("berlyand-jabin", "", "equation", "A.8"),
    ("bulte", "3", "equation", "3.6"),
    ("bulte", "3", "equation", "3.50"),
    ("bishop", "7", "equation", "7.59"),
}
STATUSES = ("complete", "extended", "consolidated", "partial", "deferred", "excluded")


def validate(records, pages):
    chapters = {(c["source"], c["chapter"]): c for c in rows("chapters")}
    expected = OTHER | {(*bank, str(i)) for bank, n in BANKS.items() for i in range(1, n+1)}
    seen = set()
    for r in records:
        key = tuple(r[k] for k in ("source", "chapter", "kind", "number"))
        if key in seen:
            raise ValueError(f"Duplicate item {key}")
        seen.add(key)
        source, chapter, _, _ = key
        if key not in expected:
            raise ValueError(f"Undeclared item {key}")
        lo, hi = 1, BOOKS[source]["pages"]
        if chapter:
            c = chapters[source, chapter]
            lo, hi = int(c["pdf_first"]), int(c["pdf_last"])
        if not (lo <= int(r["pdf_page"]) <= hi and int(r["printed_page"]) > 0):
            raise ValueError(f"Invalid page {key}")
        status, dest = r["status"], r["destination"]
        if status not in STATUSES or not r["assessment"].strip():
            raise ValueError(f"Missing judgment {key}")
        if status in ("deferred", "excluded"):
            if dest:
                raise ValueError(f"Unexpected destination {key}")
        elif dest not in pages:
            raise ValueError(f"Missing destination {key}")
    if seen != expected:
        raise ValueError(f"Missing items {sorted(expected - seen)}")
    return Counter(r["status"] for r in records)


def check_reading_map(text):
    decisions = Counter(r["status"] for r in rows("coverage"))
    for status in STATUSES:
        if f"| {status.title()} | {decisions[status]} |" not in text:
            raise ValueError(f"Stale coverage count for {status}")
    counts = {part: len(rows(part)) for part in PARTS}
    listed = re.findall(r"\]\(([\w-]+)\.csv\) \| [^|]+ \| (\d+) \|", text)
    if [(name, int(n)) for name, n in listed] != list(counts.items()):
        raise ValueError(f"Stale passage table, expected {counts}")
    if f"to {sum(counts.values())} source entries" not in text:
        raise ValueError("Stale passage total")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gaps", action="store_true", help="List partial and deferred items")
    args = parser.parse_args()
    pages = contents("book")
    records = rows("coverage")
    check_reading_map((ROOT / "knowledge/README.md").read_text(encoding="utf8"))
    counts = validate(records, pages)
    print(f"{len(records)} items within the declared scope")
    for status in STATUSES:
        print(f"{status:14} {counts[status]}")
    if args.gaps:
        for r in records:
            if r["status"] in ("partial", "deferred"):
                page = pages[r["destination"]][0] if r["destination"] else "-"
                print(f"{r['source']} p.{r['printed_page']} {r['kind']} {r['number']} "
                      f"-> {page}  {r['assessment']}")


if __name__ == "__main__":
    main()

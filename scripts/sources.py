"""Check optional local reading copies without exposing their fingerprints."""
import hashlib
import json
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]


def verify(folder, spec):
    path = folder / spec["filename"]
    if not path.is_file():
        return "missing"
    pins_path = folder / "pins.json"
    pins = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    if path.stem in pins:
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != pins[path.stem]:
                return "different file or edition"
    try:
        with pymupdf.open(path) as pdf:
            if len(pdf) != spec["pages"]:
                return "page count mismatch"
    except (pymupdf.FileDataError, pymupdf.EmptyFileError, RuntimeError):
        return "different file or edition"
    return "verified" if path.stem in pins else "page count only"


if __name__ == "__main__":
    sources = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
    bad = False
    for source, spec in sources.items():
        result = verify(ROOT / "sources", spec)
        print(f"{source:18} {result}")
        bad |= result not in {"verified", "page count only"}
    raise SystemExit(int(bad))

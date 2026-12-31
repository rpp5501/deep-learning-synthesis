"""Check the three reading chapters independently of the published PDF snapshot."""
import re
from xml.etree import ElementTree

from figures import structures
from scripts import build
from scripts.references import ROOT, rows
from scripts.source_review import check_pages


def test_structures_pages(tmp_path, monkeypatch):
    monkeypatch.setattr(build, "OUT", tmp_path)
    volume = ROOT / "volumes/02-transformers"
    number = 125
    for part, count in (("vision", 6), ("graphs", 4), ("multimodal", 4)):
        records = rows(part)
        check_pages(records)
        assert {int(r["lesson"]) for r in records} == set(range(1, count+1))
        md = (ROOT / "docs" / (part + ".md")).read_text(encoding="utf8")
        assert md.count("<summary>") == count+1
        paths = [volume / (part+".tex"), ROOT / "exercises" / (part+".tex"),
                 volume / (part+"-recall.tex")]
        for path, expected in zip(paths, [count, 2, 1]):
            pages = re.split(r"(?m)(?=^\\lesson\{)", path.read_text(encoding="utf8").strip())[1:]
            assert len(pages) == expected
            for page in pages:
                blocks = page.strip().split("\n\n")
                for block in blocks[1:]:
                    if block.startswith(r"\chart{"):
                        name = block[7:-1]
                        assert f"(structures/{name}.svg)" in md
                        ElementTree.parse(ROOT / "docs/structures" / (name+".svg"))
                        structures.plot(name, tmp_path / (name+".png"))
                    elif not block.startswith("\\"):
                        assert block.removeprefix("• ") in md
                number += 1
                equations = sum(b.startswith(r"\[") for b in blocks)
                fig, title = build.render(blocks, number, "book", range(1, equations+1))
                assert title in md
                fig.clear()

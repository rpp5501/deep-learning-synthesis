import json
import re

import pymupdf as pdf
import pytest

from scripts.build import contents, lines
from figures import widgets
from scripts.compact import cards, drive_sources, margin, page_sources, source_note, source_url
from scripts.references import BOOKS, reading_map, public_url, source_items


IDS = {key: f'example_file_{i:02d}' for i, key in enumerate(BOOKS)}


def test_prompts_match_manuscript():
    notes = cards()
    assert list(notes) == list(contents('book'))
    for title, question, answer in notes.values():
        assert title and question.endswith('?') and answer


def test_margin_wraps_and_keeps_writing_space():
    with pdf.open() as doc:
        page = doc.new_page(width=720, height=720)
        notes = cards()
        margin(page, [(k, notes[k]) for k in ('ATTENTION/01', 'ATTENTION/02')])
        assert len(list(page.annots())) == 2
        assert 'YOUR NOTES' in page.get_text()
        assert all(522 < b[0] and b[2] <= 692 for b in page.get_text('blocks'))


def test_bullet_keeps_inline_equation_together():
    rows = list(lines(r'Change the last value by $10 + 1$ and compare the reads.', 105, 10.5, True))
    assert len(rows) > 1
    assert any('$10 + 1$' in row for row in rows)


def test_private_map_requires_all_pinned_editions(tmp_path):
    path = tmp_path / 'drive-sources.json'
    assert drive_sources(path) == {}
    path.write_text(json.dumps(IDS), encoding='utf8')
    assert drive_sources(path) == IDS
    path.write_text(json.dumps({'prince': IDS['prince']}), encoding='utf8')
    with pytest.raises(ValueError, match='every pinned'):
        drive_sources(path)


def test_every_private_reference_uses_physical_page_and_public_fallback():
    for records in reading_map().values():
        for r in records:
            assert source_url(r, {}) == public_url(r)
            if r['source'] in IDS:
                expected = f"https://drive.google.com/file/d/{IDS[r['source']]}/view#page={r['pdf_page']}"
                assert source_url(r, IDS) == expected
                assert expected in source_note(r, IDS)
                assert f"(PDF {r['pdf_page']})" in source_note(r, IDS)
            else:
                assert source_url(r, IDS) == public_url(r)


def test_drive_footer_splits_same_chapter_into_exact_pages():
    rows = reading_map()['ATTENTION/03']
    links = dict(source_items(rows, set(), resolve=lambda r: source_url(r, IDS)))
    assert links['Prince 208'].endswith('#page=222')
    assert links['210'].endswith('#page=224')
    assert links['212'].endswith('#page=226')
    assert links['214'].endswith('#page=228')
    assert links['Bishop 366'].endswith('#page=382')


def test_each_page_lists_the_passages_it_cites_and_none_is_lost():
    rows = [{'source': 'prince', 'pdf_page': page} for page in ('224', '226', '228')]
    credit = '<a data-source="prince" data-page="{}" data-title="x">1</a>'.format
    found = page_sources({'A/01': credit(224), 'A/01-2': credit(226), 'A/01-3': ''}, {'A/01': rows})
    assert [[r['pdf_page'] for r in found[tag]] for tag in found] == [['224', '228'], ['226'], []]


def test_experiments_share_no_script_names_or_ids():
    found = [text for name, text in vars(widgets).items() if name.isupper() and isinstance(text, str)]
    assert len(found) >= 8
    assert all('<script>\n(() => {' in text and '})();\n</script>' in text for text in found)
    ids = [i for text in found for i in re.findall(r'\bid="([\w-]+)"', text)]
    assert len(ids) == len(set(ids))

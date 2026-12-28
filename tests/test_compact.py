from scripts.build import contents, lines
from scripts.compact import cards, margin
import pymupdf as pdf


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

"""Pandoc is an optional renderer. Exercise a complete miniature lesson."""
import shutil

import pytest

from scripts.pandoc_html import as_latex, export


def test_macro_expansion():
    assert as_latex(r"\topic{Keep the heading}") == r"\subsection{Keep the heading}"
    assert as_latex(r"\chart{read}") == r"\includegraphics{build/read.png}"


@pytest.mark.skipif(not shutil.which("pandoc"), reason="optional HTML export")
def test_math_and_navigation(tmp_path):
    pages = {"PRACTICE/01": (1, "Question"), "SOLUTIONS/01": (2, "Answer")}
    blocks = [[r"\lesson{PRACTICE / 01}{Question}", r"\topic{Try it}",
               r"\focus{What is $2^3$?}", r"\credit{Check the next page.}"],
              [r"\lesson{SOLUTIONS / 01}{Answer}", r"\[2^3=8.\]", r"\credit{Example.}"]]
    export("book", blocks, pages, pages, {}, tmp_path)
    html = (tmp_path / "book.html").read_text(encoding="utf8")
    assert html.count("<math ") == 2
    assert 'href="#p2">Worked solutions' in html
    assert 'href="#p1">Questions' in html
    assert "Try it</h2>" in html and "<blockquote>" in html

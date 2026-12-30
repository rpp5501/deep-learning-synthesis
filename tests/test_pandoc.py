"""Pandoc is an optional renderer. Exercise a complete miniature lesson."""
import re
import shutil

import pytest

from scripts.pandoc_html import ROOT, as_latex, export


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
    assert html.count('<span class="equation" id="eq-solutions-01-1">') == 1 and ">(1)</a>" in html
    assert 'href="#p2">Worked solutions' in html
    assert 'href="#p1">Questions' in html
    assert "Try it</h2>" in html and "<blockquote>" in html
    assert '<select id="reader-theme">' in html
    for value, label in (("light", "Light"), ("dark", "Dark mode"),
                         ("nord", "Nord Grey"), ("neon", "Neon")):
        assert f'<option value="{value}">{label}</option>' in html
    assert (ROOT / "config/themes.js").read_text(encoding="utf8") in html
    assert (ROOT / "config/themes.css").read_text(encoding="utf8") in html


@pytest.mark.parametrize("theme", ["dark", "nord", "neon"])
def test_theme_text_contrast(theme):
    css = (ROOT / "config/themes.css").read_text(encoding="utf8")
    block = re.search(r':root\[data-theme="' + theme + r'"\]\{([^}]+)\}', css).group(1)
    colors = dict(re.findall(r'--theme-([\w-]+):(#\w{6})', block))

    def luminance(hex_color):
        rgb = [int(hex_color[i:i+2], 16)/255 for i in (1, 3, 5)]
        r, g, b = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]
        return .2126*r + .7152*g + .0722*b

    # Reading text, links, captions, callouts, and the picker retain AA contrast.
    for foreground in ("ink", "heading", "accent", "hover", "muted", "callout"):
        for background in ("paper", "nav", "box", "bg"):
            light, dark = sorted((luminance(colors[foreground]), luminance(colors[background])), reverse=True)
            assert (light + .05)/(dark + .05) >= 4.5, (theme, foreground, background)

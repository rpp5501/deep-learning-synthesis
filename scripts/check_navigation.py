"""Check navigation after both public builds, without contacting publishers."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import pymupdf as pdf


class Navigation(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a":
            self.links.append(attrs.get("href", ""))


def check(folder):
    pages = {}
    documents = {}
    for edition in ("book", "review"):
        name = edition + ".html"
        html = documents[name] = Navigation()
        html.feed((folder / name).read_text(encoding="utf-8"))
        html.close()
        with pdf.open(folder / (edition + ".pdf")) as doc:
            pages[edition] = len(doc)
            for page in doc:
                links = page.get_links()
                if not links:
                    raise ValueError(f"{edition} page {page.number + 1} has no links")
                for link in links:
                    if link["kind"] == pdf.LINK_GOTO and 0 <= link["page"] < len(doc):
                        continue
                    if link["kind"] == pdf.LINK_URI:
                        url = urlsplit(link["uri"])
                        if url.scheme in ("http", "https") and url.hostname:
                            continue
                    raise ValueError(f"{edition} page {page.number + 1}: {link}")
        if not html.links or not pages[edition]:
            raise ValueError(f"Missing pages or navigation in {edition}")
        for n in range(1, pages[edition] + 1):
            if f"p{n}" not in html.ids:
                raise ValueError(f"Missing {name}#p{n}")

    for name, html in documents.items():
        for href in html.links:
            url = urlsplit(href)
            if url.scheme in ("http", "https") and url.hostname:
                continue
            target = documents.get(url.path or name)
            if (url.scheme or url.netloc or not target or not href
                    or (url.fragment and url.fragment not in target.ids)):
                raise ValueError(f"{name}: broken link {href!r}")
        print(name, len(html.links), "links checked")


if __name__ == "__main__":
    check(Path("build"))

# Optional local reading copies

This note is the only tracked file in this directory. A clone can build the chapter, run the labs and pass the tests without the source books.

For page checks, place your own copies here using the short filenames in the [manifest](../config/sources.json). Run `python scripts/sources.py` from the project root. A missing or unreadable file, a wrong page count or a mismatched pin fails the check.

A matching length alone yields `page count only`. To check the identity of a trusted local copy on later runs, add its SHA-256 digest to a private `sources/pins.json` object keyed by filename stem, such as `prince`. A matching digest and length yield `verified`. A digest identifies that file and cannot establish that a mathematical claim is correct.

Keep page images, raw text, annotations and private files in this directory or in `private/`. Never force-add them to Git.

## Jump directly to a page

After installing the dependencies, run `python scripts/build.py --local-links`. It creates the public files plus three private reading aids in the ignored `build/` directory.

- Open `book-local.pdf` or `review-local.pdf` in a desktop PDF reader that supports links between documents. Choose the underlined author and printed page. A recall heading opens the matching explanation in the chapter.
- Open `references.html` in a browser if the viewer blocks links between PDFs. It lists the exact PDF page alongside the printed page and section. The chapter and source links use the browser's page fragment syntax.

Keep `build/` beside `sources/` so the relative paths work. Missing books use online links. A matching page count alone cannot guarantee the right edition. Check the cited section when using a different printing. This feature uses the default PDF renderer. The alternative Tectonic build has no generated navigation.

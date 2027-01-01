# Deep Learning Synthesis

[Read the book · 141 pages](docs/book.pdf) · [Review from memory · 14 pages](docs/review.pdf) · [Open the thirteen PyTorch labs](notebooks/)

[8 · Vision transformers](docs/vision.md) · [9 · Graph neural networks](docs/graphs.md) · [10 · Multimodal transformers](docs/multimodal.md)

Chapters 8–10 include figures, worked solutions and recall in the links above. The PDF snapshots run through Chapter 7.

An attention head reads three values, 2, 4 and 6. It returns 4. Did it copy the middle value? Change only the 6 to a 9 and predict the new answer. Two heads can agree on the original input and disagree on the change.

Try this in plain Python. Keep the queries and keys fixed so that only the values change.

```python
def read(weights, values):
    return sum(w * v for w, v in zip(weights, values)) / sum(weights)

for values in [(2, 4, 6), (2, 4, 9)]:
    print(values, read((2, 1, 2), values), read((1, 1, 1), values))
```

<details>
<summary>What did the change reveal?</summary>

Both heads originally return 4. Increasing the last value by 3 raises the first answer by 1.2 and the second by 1. Divide each change by 3 to recover the weight on the last value. A head that simply copied the middle value would still return 4.

</details>

**From memory to attention** opens Volume II of a planned [four-volume study text](knowledge/README.md). Follow the same example from a hand calculation to a working decoder cache. **Exact attention in tiles** then recovers the answer and its gradients without saving the score matrix. **From tokens to predictions** fits a count model and a tiny decoder to three messages. Which model is more surprised by the fourth? **A working decoder** follows the same fourth message through two complete blocks. Which saved computations survive an edit? **Position and stability** moves the same words two places and asks which predictions must agree. **Inference and long contexts** asks what two readers can recover from one shared record. **Conditional computation** gives four readings to two experts. Who gets turned away when there are four places? You'll need dot products, matrix multiplication, basic probability and the chain rule.

## Read, predict, then run

Each part ends with a question set. Write down your answers before turning to the worked solutions on the next page. Use the matching notebook to test what changes when an assumption fails.

| Chapter pages | What to work out | Questions | CPU notebook |
| --- | --- | --- | --- |
| 2-18 | What can a single head read? When does order matter? | p. 17 | [01 · Attention](notebooks/01-attention.ipynb) |
| 19-33 | Can two messages leave the same final state? Can cross-attention tell them apart? | p. 32 | [02 · Recurrence](notebooks/02-recurrence.ipynb) |
| 34-50 | What survives mixing two heads, adding a residual and normalizing? | p. 49 | [03 · Transformer blocks](notebooks/03-blocks.ipynb) |
| 51-61 | Why does reusing the right keys at the wrong positions give the wrong answer? | p. 60 | [04 · Positions and decoding](notebooks/04-decoding.ipynb) |
| 62-69 | How can we merge two partial reads and recover a gradient? | p. 68 | [05 - Tiled attention](notebooks/05-tiles.ipynb) |
| 70-81 | What do we learn from remembering one word, and what do we lose? | p. 80 | [06 · From tokens to predictions](notebooks/06-predictions.ipynb) |
| 82–91 | Which saved values survive a correction to the first word? | p. 90 | [07 · A working decoder](notebooks/07-transformer.ipynb) |
| 92–103 | Does moving the same message alter the prediction? | p. 102 | [08 · Position and stability](notebooks/08-stability.ipynb) |
| 104–115 | When does a smaller cache change the answer? | p. 114 | [09 · Inference and long contexts](notebooks/09-inference.ipynb) |
| 116–125 | Can one row change another when the attention heads are gone? | p. 124 | [10 · Conditional computation](notebooks/10-routing.ipynb) |

Pages 126–127 are a delayed assessment and its key. Allow 15 minutes after a day away. Pages 128–141 also appear in the standalone review. Cover each answer and reconstruct the argument.

### Eleven experiments worth trying

- **Pages 5–6**. Add the same vector to both queries. Compare their weights before checking the reads. Lab 01 repeats the test with a rectangular mask.

- **Page 13**. Can the model learn its temperature when the read is wrong? Halve the temperature with 6 last, then repeat with 9. Compare the loss gradients in Lab 01, section 7a.
- **Page 41**. Drop the head with nonuniform weights. Its contribution to the projected update is nonzero, but the entire Post-LN block gives the same answer. Change one entry of the projection in Lab 03 to break the cancellation.
- **Pages 45–46**. Tie the key projections. Token one misses the change. Use token two to detect it and explain why copying the keys saves no parameters.
- **Pages 46–48**. Double the input, then freeze the attention weights and repeat. Compare the block matrices and reconstruct the BERT-Large budget in Lab 03 without allocating a large model.
- **Page 66**. Recover the score gradient after discarding the probabilities. Lab 05 compares a [tiled forward and backward implementation](scripts/tiled.py) with dense autograd. The Python loops teach the algebra of first derivatives. They do not measure GPU performance.
- **Pages 74–77**. Try the held-out message “go go home”. Compare each model’s loss at the third word, then move the first fork in the two-symbol example until greedy decoding wins.
- **Pages 87–88**. Change the boundary between two packets. Check every logit, then replace the first “go” and see which stored values in each block still agree.
- **Pages 93 and 101**. Move both copies of “go” and inspect the score difference. Halve the rotary angles and compare losses on familiar and new positions separately.
- **Pages 104 and 115**. Share one list between opposite queries. Change all three readings while leaving the two degree-one summaries unchanged. Can either query detect the edit?

- **Pages 116–123**. Exchange the first and third slips. Check the difference between changing a queue and changing a probability. In Lab 10 find two training rules that agree on the mean and recommend opposite steps.

## Follow a reference

Click the underlined author and page at the foot of a lesson. For example, on page 4, **Prince 214** and **Bishop 366** give the two conventions for storing tokens. [Passage notes](docs/references.md#attention-03) lists the section, equation, printed page, PDF page and a check to try. Use the PDF bookmarks or the HTML Contents menu to move between lessons. The introduction links to the first lesson and the recall sheets. Each recall heading takes you back to its explanation. Exercise pages link to their solutions and labs.

Download the PDFs if the preview ignores links. Public links lead to author releases, papers or publisher chapters. Some publishers require access. Some readers download the file or ignore page fragments.

For direct jumps into your own books, follow the [local reading instructions](sources/README.md). No source books are needed for the public version.

## Run locally

Use Python 3.11 or later in a virtual environment. A CPU is enough. Install Pandoc 3.14 for the last two commands. From the repository root, run

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python scripts/run_lab.py
python -m scripts.audit --gaps
python scripts/build.py
python scripts/build.py --pandoc
python scripts/check_navigation.py
```

The runner executes each notebook's Python cells in order with a fresh namespace. Open Jupyter at the repository root or in the notebooks directory with the same environment. Labs 05–10 import the local scripts package. The labs need no downloaded data or model weights.

The build renders the [chapter](book.tex) and [review](review.tex) into `build/` using Matplotlib and PyMuPDF. Once the dependencies are installed, the build works offline. It regenerates the figures, checks page fit and adds PDF bookmarks. The two PDFs in `docs/` are reviewed snapshots. An optional native typesetting route, `python scripts/build.py --latex`, requires Tectonic and its support bundle. Native drafts go to `build/latex/` and have different pagination and navigation.

## Read offline with Pandoc

For a reflowable edition, run `python scripts/build.py --pandoc` with Pandoc 3.14. Open `build/book.html` or `build/review.html` in a browser with native MathML support. Each file embeds the diagrams and styles. Keep the two files together for jumps from review topics to the book. External source links require a connection.

The exporter expands the lesson macros and checks the number of formulas, headings and figures. Use the browser print dialog for a paper copy. Choose A4, disable browser headers and footers, and enable backgrounds for the tinted boxes. Browser fonts and scaling can change pagination. The PDFs in `docs/` use the portable renderer for fixed page numbers and source navigation.

Choose Light, Dark mode, Nord Grey, Neon or Match my device from the Theme selector in the contents panel of either HTML edition or the compact interactive edition. The setting is remembered where browser storage is available. Figures keep their original colors on white in dark themes; printing always uses the light layout.

## Find a topic

The Contents panel of every HTML edition groups the lessons by chapter and marks the one you are reading. The lesson titles are questions, so type a topic such as *rotary* or *perplexity* in the search box above them. It searches the text, definitions and figure descriptions of every page and shows where the word occurs. Press / to reach the box and Escape to clear it. The left and right arrow keys turn to the previous and next lesson.

## Hover definitions

In either HTML edition or the interactive edition, point at a symbol such as $d_k$ or a dotted word to read its meaning on that page. Tap on a phone, or use Tab to reach the dotted words. Escape closes the box. Each covered page ends with the same definitions in a list, so nothing depends on hovering.

Edit the definitions in `config/glossary.json`, never in the lessons. Each entry lists the pages where a symbol keeps that meaning, since `p`, `L` and `T` change between arguments. Run `python -m scripts.glossary` after an HTML build to list symbols without a definition. They cover every page except the introduction, which has no symbols.

For a PDF, run `python scripts/build.py --glossary` and open `build/book-glossary.pdf`. Click a symbol or a term to open its entry in the glossary at the back. Click the entry to return to the line you were reading. The glossary groups its entries by lesson page and appears in the PDF bookmarks.

With `private/drive-sources.json` present, the book links in that PDF open Drive. The PDF page to enter there is printed under each footer link and opens the copy in `sources/` at that page. Such a PDF is private. The standard PDFs have neither a glossary nor private links.

## Equation numbers

Both builds number the displayed equations. Numbers restart with each lesson and continue across its extra pages. In the text, write "Eq. (2)" for an equation of the same lesson and "Attention 03, Eq. (2)" for another. The builds link both forms and stop if the equation is missing. In HTML, click a number to get a link to that equation. Source notes keep the books' own numbers, such as "Eq. 12.14". Native LaTeX drafts are not numbered.

## Lesson and source links

Write lesson references as plain text, such as Attention 07 or Lab 03. Both builds link them, and the HTML editions preview the lesson on hover. A reference to a missing lesson stops the build. Page numbers in the source notes link to the cited page, using the offset of the nearest reviewed passage.

Google Drive ignores page numbers in links and opens at page 1, as tested on 30 December 2026. The private interactive edition therefore opens the PDFs in `sources/` when read from disk, and keeps Drive as a second choice that copies the page number. To build it on another machine, put the folder address, such as `file:///C:/books/`, in `private/local-sources.txt`.

## Compact annotated textbook

After both public builds, run `python -m scripts.compact` from the root. This optional step uses a local Chromium browser for print layout. Set `BOOK_BROWSER` to its executable if detection fails. The checked build used Edge on Windows with Times New Roman, Arial and Cambria Math. Fonts and browser versions can change page breaks.

- Open `build/Attention-annotated.pdf` to study the full lessons with shorter spacing. Cover the right margin to predict, then uncover the check. The margin has room for handwriting and a PDF comment for each prompt. Use the bookmarks and internal links. The linked passage index uses the standard edition's page numbers.
- Open `build/Attention-interactive.html` offline. In the first lesson, move the last measurement from 6 to 9, then to 16. Compare copying, uniform averaging and the attention read. Then choose the middle one and raise it by one to check the margin question. On page 13, vary the temperature for both value columns. On page 47, scale the input and compare frozen and recomputed attention. On page 77, vary the first branch probability and compare all four paths. On page 87, move the packet boundary and count the missing pairs. On page 93, move both copies of “go” and compare the weights. On page 115, change the tide record and compare the responses. On page 118, swap the arrival order and try all three admission policies. Reveal a check or a recall answer when ready. External references and notebooks require a connection.

Both editions use the lesson order in `book.tex`. Edit the original study prompts in `knowledge/compact-notes.txt` in that order. Each line contains a tag, title, question and answer separated by vertical bars. Keep personal annotations outside the repository.

In the interactive edition, drag the divider beside Contents to adjust the sidebar width. Use left/right arrows while the divider has focus, or double-click it to reset. The browser remembers the chosen width when local storage is available. On narrow screens Contents remains a collapsible menu.

For the private Drive edition, create `private/drive-sources.json` with each key from `config/sources.json` mapped to the file ID of the matching PDF in your Drive. Confirm the Drive checksum against the reviewed local edition pin before using it. The compact build uses those IDs and the physical PDF page numbers from the passage table for source footers and the expanded notes. No private IDs belong in Git. Each page lists the passages its own source note cites. On the Windows computer that holds `sources/`, these links open your copies at the cited page. On a phone or another computer they open Drive, which starts at page 1, so the notes show the PDF page to enter. With no mapping, the same build uses public URLs.

## Check the reasoning

- The [attention review](audits/attention.md), [prediction review](audits/predictions.md), [decoder review](audits/transformer.md), [stability review](audits/stability.md), [inference review](audits/inference.md) and [routing review](audits/routing.md) separate proofs, numerical tests and remaining questions.
- The [reading map](knowledge/README.md) connects the chapter to five books, a correction sheet and nineteen papers. The [source inventory](config/sources.json) identifies the editions, and the [paper list](knowledge/papers.csv) links to specific versions.
- The [notation guide](config/notation.yaml) records the two token conventions. The [correction register](config/errata.json) distinguishes published corrections from editorial conjectures.
- The [source-first inventory](knowledge/coverage.csv) records 95 decisions, including gaps. The audit checks identifiers, destinations and required fields.
- The [Volume II outline](volumes/02-transformers/README.md) lists the next topics. The other volumes are at the planning stage.

The original source books and private annotations stay outside this repository. Reading the chapter, running the labs, testing and rebuilding require no copies of those books.

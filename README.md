# Deep Learning Synthesis

[Read the chapter · 41 pages](docs/book.pdf) · [Review from memory · 5 pages](docs/review.pdf) · [Open the four PyTorch labs](notebooks/)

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

**From memory to attention** is the first self-contained chapter of a planned [four-volume study text](knowledge/README.md). It follows this example from a hand calculation to a working decoder cache. You'll need dot products, matrix multiplication, basic probability and the chain rule.

## Read, predict, then run

Each part ends with five questions. Write down your answers before turning to the worked solutions on the next page. Use the matching notebook to test what changes when an assumption fails.

| Chapter pages | What to work out | Questions | CPU notebook |
| --- | --- | --- | --- |
| 2–10 | What can a single head read? When does order matter? | p. 9 | [01 · Attention](notebooks/01-attention.ipynb) |
| 11–19 | Can two messages leave the same final state? Can cross-attention tell them apart? | p. 18 | [02 · Recurrence](notebooks/02-recurrence.ipynb) |
| 20–28 | What survives mixing two heads, adding a residual and normalizing? | p. 27 | [03 · Transformer blocks](notebooks/03-blocks.ipynb) |
| 29–36 | Why does reusing the right keys at the wrong positions give the wrong answer? | p. 35 | [04 · Positions and decoding](notebooks/04-decoding.ipynb) |

Page 1 is a reading guide. Pages 37–41 also appear in the standalone review. Return to those prompts after a break and reconstruct the argument without the chapter.

## Follow a reference

Click the underlined author and page at the foot of a lesson. For example, on page 4, **Prince 214** and **Bishop 366** give the two conventions for storing tokens. [Passage notes](docs/references.md#attention-03) lists the section, equation, printed page, PDF page and a check to try. The reading guide and recall headings jump to the matching explanations. Exercise pages link to their solutions and labs.

Download the PDFs if the preview ignores links. Public links lead to author releases, papers or publisher chapters. Some publishers require access. Some readers download the file or ignore page fragments.

For direct jumps into your own books, follow the [local reading instructions](sources/README.md). No source books are needed for the public version.

## Run locally

Use Python 3.11 or later in a virtual environment. A CPU is enough. From the repository root, run

```sh
python -m pip install -r requirements.txt
python -m pytest -q
python scripts/run_lab.py
python scripts/build.py
```

The runner executes each notebook's Python cells in order with a fresh namespace. For interactive use, open a notebook in Jupyter with the same environment. The labs need no downloaded data or model weights.

The build renders the [chapter](book.tex) and [review](review.tex) into `build/` using Matplotlib and PyMuPDF. Once the dependencies are installed, the build works offline. It regenerates the figures, checks page fit and adds PDF bookmarks. The two PDFs in `docs/` are reviewed snapshots. An optional native typesetting route, `python scripts/build.py --latex`, requires Tectonic and its support bundle. Recheck pagination if you use it.

## Check the reasoning

- The [review record](audits/attention.md) separates proofs, numerical tests and remaining questions.
- The [reading map](knowledge/README.md) connects the chapter to five books, a correction sheet and four papers. The [source inventory](config/sources.json) identifies the editions, and the [paper list](knowledge/papers.csv) links to specific versions.
- The [notation guide](config/notation.yaml) records the two token conventions. The [correction register](config/errata.json) distinguishes published corrections from editorial conjectures.
- The [Volume II outline](volumes/02-transformers/README.md) lists the next topics. The other volumes are at the planning stage.

The original source books and private annotations stay outside this repository. Reading the chapter, running the labs, testing and rebuilding require no copies of those books.

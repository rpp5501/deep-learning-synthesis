# Reading map

The [chapter inventory](chapters.csv) maps 89 numbered chapters from [five books](../config/sources.json) to their primary volumes. The same source can contribute to several volumes. An indexed chapter has a location. A chapter marked `pilot excerpt` has contributed selected material. Full coverage still requires checking individual proofs, examples, figures and exercises.

| Volume | Learning path | State |
| --- | --- | --- |
| [I](../volumes/01-foundations/README.md) | Probability, linear models, kernels, optimization and symmetry | Planned |
| [II](../volumes/02-transformers/README.md) | Recurrence, attention, transformer systems and graphs | [First seven chapters](../docs/book.pdf) available |
| [III](../volumes/03-generative-models/README.md) | Latent variables, generative models and control | Planned |
| [IV](../volumes/04-advanced-theory/README.md) | Learning theory, scientific ML, reliability and ethics | Planned |

## Start with the sources

The [coverage inventory](coverage.csv) works from source item to destination. Each record names a printed page, a physical page and the decision about that specific learning objective. Chapter and edition identify the original in the [source manifest](../config/sources.json). Exercise, equation and figure numbers are local to the indicated chapter unless the full number is given.

| Status | Items | Meaning |
| --- | ---: | --- |
| Complete | 16 | The identified operation or argument is taught |
| Extended | 51 | A derivation, test or qualification goes beyond it |
| Consolidated | 10 | A shared treatment carries the idea |
| Partial | 0 | A named part remains |
| Deferred | 18 | The topic is still outside these lessons |
| Excluded | 0 | Requires an explicit reason for removal |

Run `python -m scripts.audit --gaps` to print open items and current book pages. The [scope](../scripts/audit.py) lists six counted sets and five individual items separately from the CSV. These checks cannot certify the mathematical explanations. The remaining chapters, unnumbered examples and most figures and proofs still need inventory.

## Start with a lesson

The [passage index](../docs/references.md) works back from lessons to 250 source entries. Edit the tables and rebuild to refresh links. Each row records a locator, a role and a check. Physical PDF pages start at 1. Printed pages follow the source labels. The lesson numbers index the ordered tags in [lessons.json](../config/lessons.json). A continuation shares its opening page's references.

| Evidence | Book pages | Entries |
| --- | --- | ---: |
| [Single-head attention](attention.csv) | 2-16 | 28 |
| [Recurrence and cross-attention](recurrence.csv) | 19-31 | 30 |
| [Transformer blocks](blocks.csv) | 34-48 | 38 |
| [Positions and decoding](positions.csv) | 51-59 | 19 |
| [Exact attention in tiles](tiles.csv) | 62-67 | 12 |
| [From tokens to predictions](predictions.csv) | 70–79 | 23 |
| [A working decoder](transformer.csv) | 82–89 | 20 |
| [Position and stability](stability.csv) | 92–101 | 30 |
| [Inference and long contexts](inference.csv) | 104–113 | 30 |
| [Conditional computation](routing.csv) | 116–123 | 20 |

For entries without a numbered chapter consult Appendix A of Berlyand and Jabin, the correction sheet or the [versioned papers](papers.csv). The [correction register](../config/errata.json) distinguishes official errata from editorial conjectures.

## Required review before publication

For each changed lesson compare the rendered, versioned originals and applicable corrections to the draft, figures, practice, solutions, recall and lab. Verify private copies against the edition pins. Check printed and physical page numbers separately. Record the compared pages, conclusions, unresolved differences and tests in a dated audit section. On a new chapter, verify its page offsets against the rendering before extending the offset table in [the checker](../scripts/source_review.py).

Record each part, date, evidence heading and passage count in [the review ledger](source-review.json). Leave any unfinished review pending. Run `python -m scripts.source_review` and record the displayed public input digest only after reviewing the changes since the last accepted digest. Unchanged passages can retain their earlier evidence. Rebuild the reading guide and rerun the tests, labs, builds and navigation checks.

The digest covers the manuscript, exercises, passage tables, figures, labs and the scripts that labs import. It leaves out the files listed as presentation in the checker, such as the PDF and HTML renderers. A new script counts as content until someone lists it there. The definitions in `config/glossary.json` make claims too, so the ledger tracks them separately. Set their status to `compared with books` or `compared with sources` and record their digest only after that comparison. The first still counts as unfinished.

CI rejects missing, pending or stale evidence. A matching digest identifies the reviewed inputs. The reviewer remains responsible for the comparison. Never commit private files, fingerprints of source copies or extracts.

## Chapters 8–10

The separate reading edition adds [14 vision passages](vision.csv), [11 graph passages](graphs.csv) and [8 multimodal passages](multimodal.csv). See the [audit](../audits/structures.md). The counts above still describe the published PDFs.

## Limits of the map

Bookmarks delimit physical page ranges. Bishop Appendix A starts at PDF 618 despite a missing top-level bookmark. The Bülte part dividers at PDF 401 and 591 sit outside the numbered chapters. Printed page offsets change within books.

Include the Prince notation, mathematics and probability appendices (PDF 451–476), the Bishop appendices (618–631) and Berlyand and Jabin's chain rule appendix (152–153) in the foundations audit. Aggarwal's correction at PDF 500 concerns supplementary material. Consult each original index before marking a topic complete.

For new topics, record the claim, hypotheses, supporting pages, destination and a test of where the claim can fail. Compare the draft against the original pages in both directions. Retain distinct proof methods and examples, account for figures and exercises individually, and flag unreviewed passages.

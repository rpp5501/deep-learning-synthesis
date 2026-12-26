# Reading map

The [chapter inventory](chapters.csv) maps 89 numbered chapters from [five books](../config/sources.json) to their primary volumes. The same source can contribute to several volumes. An indexed chapter has a location. A chapter marked `pilot excerpt` has contributed selected material. Full coverage still requires checking individual proofs, examples, figures and exercises.

| Volume | Learning path | State |
| --- | --- | --- |
| [I](../volumes/01-foundations/README.md) | Probability, linear models, kernels, optimization and symmetry | Planned |
| [II](../volumes/02-transformers/README.md) | Recurrence, attention, transformer systems and graphs | [First chapter](../docs/book.pdf) available |
| [III](../volumes/03-generative-models/README.md) | Latent variables, generative models and control | Planned |
| [IV](../volumes/04-advanced-theory/README.md) | Learning theory, scientific ML, reliability and ethics | Planned |

## Find a passage

Open the [clickable passage index](../docs/references.md) to follow a citation. Its 70 entries come from the four tables below. Edit the tables and rebuild to refresh the links.

Each row links an idea to a locator, its role in the argument and a way to check it. Read `pdf_page` as the physical page starting at 1 and `printed_page` as the label on the page. The `lesson` column counts teaching pages within the part. In the final part, lessons 1–3 correspond to Position 01–03 and lessons 4–6 to Decoding 01–03.

| Evidence | Chapter pages | Anchors |
| --- | --- | --- |
| [Single-head attention](attention.csv) | 2–8 | 16 |
| [Recurrence and cross-attention](recurrence.csv) | 11–17 | 21 |
| [Transformer blocks](blocks.csv) | 20–26 | 22 |
| [Positions and decoding](positions.csv) | 29–34 | 11 |

For a source without a chapter number, consult the [correction sheet](../config/sources.json) or the [versioned papers](papers.csv). See the [correction register](../config/errata.json) for the status of each proposed change.

## Limits of the map

Bookmarks delimit physical page ranges. Bishop Appendix A starts at PDF 618 despite a missing top-level bookmark. The Bülte part dividers at PDF 401 and 591 sit outside the numbered chapters. Printed page offsets change within books.

Include the Prince notation, mathematics and probability appendices (PDF 451–476), the Bishop appendices (618–631) and Berlyand and Jabin's chain rule appendix (152–153) in the foundations audit. Aggarwal's correction at PDF 500 concerns supplementary material. Consult each original index before marking a topic complete.

For new topics, record the claim, hypotheses, supporting pages, destination and a test of where the claim can fail. Compare the draft against the original pages in both directions. Retain distinct proof methods and examples, account for figures and exercises individually, and flag unreviewed passages.

# Conditional computation · M5C

## Rendered pages and corrections

30 December 2026. Compared the [20 entries](../knowledge/routing.csv) with rendered pages. All six local edition checks passed and the five textbooks and Bishop correction sheet matched their Drive copies. The print and PDF numbers below are one-based. Editions are in [the manifest](../config/sources.json).

- Prince, Ch. 12, print 216 / PDF 230, Fig. 12.7 and Eq. 12.13. The independent column networks become row operations here. Isolate the second residual before normalization. Compare print 213 / PDF 227 on equivariance and 224 / 238 on visible prefixes. The new queue is a counterexample to inferring causality from a correct attention mask alone.
- Bishop and Bishop, Ch. 12, print 362 / PDF 378, §12.1.3. Single-value retrieval need not sample. The correction sheet of 12 July 2025, PDF 4, corrects the diagonal single-weight case after Eq. 12.4. The lesson makes no claim that choosing an arbitrary single value preserves the input.
- Aggarwal, corrected second edition, Ch. 12, print 440 / PDF 454 following Fig. 12.3, and print 485 / PDF 499, exercise 1. The two training rules now have a worked comparison on pp. 122–123, practice 5 and an exact two-outcome check. A deterministic argmax demonstration alone would have left this deferred. Coverage now counts 16 complete, 51 extended, 10 consolidated and 18 deferred among the same 95 objectives.
- [Shazeer et al. v1](https://arxiv.org/pdf/1701.06538v1#page=3), printed/PDF 3 of 19, Eq. 1. The sparse sum supplies the mechanism. The scalar gate, input order and retry are explicit teaching choices.
- [Fedus et al. v3](https://arxiv.org/pdf/2101.03961v3#page=5), printed/PDF 4–8 of 40, Figs. 2–3 and Eqs. 1–6. The Switch gate retains the selected probability. The capacity factor precedes our integer rounding. The auxiliary loss uses pre-capacity votes. With coefficient one and probabilities for A of .51, .51, .51, .01 the product gives .885, below the balanced value. This is an original qualification of the minimum claim after Eq. 6, not an official erratum. No benchmark or training-speed conclusion is implied.

## Checks by token identity

The queues hold two tokens each. The three policies return (4,8,12,27), (4,8,6,27) and (4,8,18,27) in the original order. When c precedes b and a, a loses its update. The fourth token never loses its place over the 24 orders. Lab 10 compares the gather and scatter implementation with an independent dense scalar calculation and restores the original order after priority dispatch. Tests also cover ties, padding, empty experts, both capacity extremes and fixed versus growing prefixes.

With the expert decision fixed, the gate slope is about 1.1797 and the balancing slope for the shared A bias is .08836. The soft and expected sampled losses have opposite slopes, about .912 and −2.359. A sampled A has the wrong sign with probability .731 before subtraction of the baseline. The notebook sums both outcomes exactly. This verifies the expectation without claiming a variance reduction for arbitrary baselines.

## Local verification · 30 December 2026

All 256 tests, ten CPU notebooks, the scope audit and the rendered-source check passed. Built the public PDFs (141 and 14 pages) and Pandoc HTML (495 and 112 links). Checked the PDFs in grayscale, including the new chapter and recall. The opening page matches the previous edition pixel for pixel at default resolution. The private print edition has 123 pages and 141 bookmarks. The compact checks covered 789 PDF and 1,372 HTML links with 111 distinct source targets.

At a 390 px emulated viewport the public book, recall and interactive editions fit without document overflow. Checked the routing control for both arrival orders and all three policies, all eight new recall links, and the wrap of the link arrows. The interactive edition contains 84 recall disclosures. Remote CI is separate from these checks. No independent learner trial, hardware benchmark or native TeX build was performed.

## Next · M5D

Use the four labeled records as a two-by-two image, a small graph and a set of keys for a shorter collection of queries. Predict which label changes when a boundary moves. Compare the outputs when the rows and mask move together and when only the rows move. Begin with Prince’s patch and shifted-window figures and verify new chapter offsets before recording coverage. Preserve the distinction between permuting independent nodes and changing a causal history.

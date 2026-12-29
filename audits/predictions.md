# From tokens to predictions

[Rendered source review, 29 December 2026](middle-review.md) supersedes the source-access limitations below. Page numbers and counts in the original audit describe its build.

Reviewed 28 December 2026. [Five lessons](../volumes/02-transformers/predictions.tex) occupy pages 70–79. [Questions and solutions](../exercises/predictions.tex) follow on 80–81. The earlier delayed transfer case is on 82–83. The new [recall page](../volumes/02-transformers/predictions-recall.tex) is page 91 in the book and page 8 in the separate edition. [Lab 06](../notebooks/06-predictions.ipynb) uses the same three training messages throughout.

## Where the fourth message costs more

We withhold “go go home” from both fits. We count STOP, exclude padding and average over the eight training targets or the four test targets. Natural logarithms give the loss in nats per target.

| Predictor | Training | Fourth message |
| --- | ---: | ---: |
| Fitted bigram | 0.519860 | 0.693147 |
| One causal head, residual and readout | 0.411986 | 3.888869 |

- The three training messages cost the bigram 3, 1 and 2 bits. The withheld message costs 4 bits. Repeated copies of the same prefix after the first “go” impose a training floor of 3 ln(3)/8 on a deterministic causal predictor that sees no message identity. This follows by maximizing the product of three probabilities with unit sum. The separate single-message fit can reach a loss below 0.000001.
- The decoder used width eight, learned absolute positions, seed 0, CPU float64, PyTorch 2.9.1+cpu and 120 full-batch Adam steps at 0.03. In this run the test targets cost approximately 0.000003, 1.092788, 14.462332 and 0.000353 nats. The third target explains the gap. The only training message with the prefix “go go” ended there. The fourth position had no scored training example and contributed little in this run. One message cannot establish a general ranking.
- The two-step tree gives AA probability 0.33 and BA probability 0.36. At first-branch probability p the best leaves tie when 0.55p = 0.90(1 − p), or p = 18/29. The slider brackets this crossing. The transfer problem changes both the number and the weights of the leaves.
- The leakage tests distinguish misaligned targets, a visible future key and an unchanged token on the residual path. The translation example gives a rectangular three-by-two score matrix. The source may be visible in full even though the target is causal. Cache comparisons check numerical equivalence for the small decoder. No timing claim follows.

## Sources and scope

The [23 passage records](../knowledge/predictions.csv) bring the index to 150 entries. Compared the segmentation and shift diagrams with Prince’s explanations and captions, the derivations and search argument with Bishop and Bishop, and the single-stream translation alternative with Aggarwal. The July 2025 [corrections](../config/errata.json) on pages 4 and 5 address the trigram context and the winning sequence BA. The extracted exercise table was ambiguous. The [rendered check](middle-review.md#two-different-trees) resolves the entries and explains the need for an original example.

The comparison used Drive text and captions and the published corrections. Page mappings follow the source inventory. The original textbook glyphs, page images and private file checksums remain unverified. No private source PDFs were available to the local verifier. The public and simulated local-link checks cannot establish that the private files open on a reader’s machine.

The [inventory](../knowledge/coverage.csv) now records 16 complete, 40 extended, 10 consolidated, 6 partial and 23 deferred objectives. Five partial and ten deferred items advanced. These 95 decisions cover a selected sample. They give no completeness estimate for the four volumes.

## Local verification

- Passed 112 tests, all six CPU notebooks and the coverage audit. Built 91 book pages and eight recall pages, plus matching Pandoc HTML sections. Checked 315 book and 64 recall navigation links. The opening rendered pixel-identically and the text on pages 1–69 was preserved.
- Inspected the new figures, grayscale pages, worked solutions and recall. Adjusted the tall product on page 74 and checked the earlier use on page 22. Kept the compact diagrams with their captions. Edge produced 73 compact pages with 91 bookmarks. The checker examined 448 PDF links and 697 HTML links for destination or URL form.
- At 390 px in Edge, checked the five slider settings, all 48 answer toggles, internal destinations, page width and jumps from recall to the new lessons. Native TeX, other browsers, live external destinations, remote workflows and learner outcomes remain outside these local checks.

## Next task

Start M4 with a fixed, hand-checkable forward pass through a complete causal decoder. Trace the individual heads, output projection, normalization, feed-forward branch and logits on the same shifted batch before training. Compare logits, loss and gradients with an independent reference. Then split the input at several boundaries and check the offset mask, cached logits and actual key and value storage.

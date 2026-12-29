# A working decoder

[Rendered source review, 29 December 2026](middle-review.md) supersedes the source-access limitations below. Page numbers and counts in the original audit describe its build.

Reviewed 28 December 2026. [Pages 82–89](../volumes/02-transformers/transformer.tex) follow a fixed prediction through both residuals, then train a fresh two-block model. [Questions and solutions](../exercises/transformer.tex) occupy pages 90–91. The earlier delayed assessment moves to 92–93. The [shared recall page](../volumes/02-transformers/transformer-recall.tex) is page 102 in the book and page 9 in the separate edition. [Lab 07](../notebooks/07-transformer.ipynb) runs offline after dependency installation.

## Three votes for one prediction

At the first “go” the fixed head scores are (0, ln 3) and (0, 0). The joined read is (1, 1/2, 0, −1) divided by the square root of 1.00001. The residual, hidden activation and final normalization give logits (1.34395, 0.54172, −0.69541). The tests intercept both the joined read and the output of the block. Silencing the hidden unit leaves the read intact and changes all three logits. In the three training rows the shared logit derivative sums to (0.1126, −0.0185, −0.0941) after dividing by eight scored targets.

The [working decoder](../scripts/transformer.py) has 1,240 parameter entries including the fixed padding row. It uses learned positions, two pre-normalized blocks, two heads each, width eight, hidden width sixteen and a separate vocabulary projection. The three training messages are “go go”, “go” and “go home”. The fourth message “go go home” never enters an update. We include STOP and skip padded targets. All four checkpoints were chosen in advance.

| Adam updates | Train nats per target | Held-out nats per target | First query matrix gradient norm |
| ---: | ---: | ---: | ---: |
| 0 | 1.066660 | 1.103572 | 0.014045 |
| 10 | 0.427649 | 1.268052 | 0.001722 |
| 40 | 0.412885 | 2.055592 | 0.002586 |
| 120 | 0.412243 | 2.283413 | 0.000514 |

CPU PyTorch 2.9.1+cpu, float64, seed 0, full-batch Adam at 0.03. With sampling seed 23 both generation routes emitted “go go” and STOP. The fitted training score approaches the bound 3 ln(3)/8. One held-out message cannot rank these architectures. The rounded run is a regression check on this environment. Initialization, arithmetic and sampling may vary by release.

## Tests that can disagree

- The [functional reference](../scripts/decoder_reference.py) reuses the weights and PyTorch autograd. It constructs feature statistics and masks separately, computes one head at a time with scaled dot-product attention and gathers log probabilities. Across the four training checkpoints the maximum absolute discrepancies were below 2e-15 in logits, 6e-17 in mean loss and 2e-16 in parameter gradients. The notebook tolerance is 1e-10. A separate seed-7 central difference perturbed a first-block query weight by 1e-5 and agreed within 1e-9.
- All eight partitions of the four unpadded inputs agreed with full inference at every row and in both layers’ cached keys and values. A faulty upper-left mask passes the square trial. After two saved positions it hides four legitimate pairs. The next home logit moves by about 0.543 with the winning token unchanged. Only the mask was altered.
- Replacing the first go by home left the second go’s first-block value intact. The largest change in its second-block value was 0.109. Replaying after START recovered the edited run. Reusing the stale three-position prefix gave a final error of 0.160. The cache validator checks shape and dtype. Callers must keep track of token history, positions and model identity.
- Two layers of key and value tensors occupy 1,024 bytes at four positions. The packet exercise checks a different width, batch, length and storage precision. These are logical payloads. No allocator, bus traffic, runtime or GPU speed was measured.

## Source decisions

The [20 new records](../knowledge/transformer.csv) bring the passage index to 170. The comparison used the original Drive text and captions. Printed and physical page mappings follow the project editions.

- Prince, pp. 215–216 and 236 (PDF 229–230 and 250). Distinguish the post-normalized diagram from the pre-normalized construction. Equation 12.17 adds positions to both queries and keys. A query-only change is a separate control, correcting the earlier coverage note. Problem 12.7 motivates the append proof.
- Bishop and Bishop, pp. 369–370 and 383–384 (PDF 385–386 and 399–400). Used the two pre-normalized branches and vocabulary map. Checked the [July 2025 corrections](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=4) and retained the existing qualification about the input span.
- Aggarwal, pp. 443–444 and 485 (PDF 457–458 and 499). Exercise 7 now has a causal version of the translator’s read. The last word stays fixed while the previous word reverses a two-choice prediction. The scalar examples and classifier are original.
- [Shazeer v1, pp. 4–5](https://arxiv.org/pdf/1911.02150v1#page=4) gives the one-step cache shapes and shared-key alternative. The packet intervention and edit proof extend that calculation. Dandekar and colleagues’ early-access Chapter 2, Fig. 2.15 and Listing 2.2, informed the comparison of old and new work. We did not transfer timing results.

Two partial decisions moved to extended. The 95-item inventory now has 16 complete, 42 extended, 10 consolidated, 4 partial and 23 deferred decisions. This sample leaves most of the four-volume plan unexamined.

## Verification and limits

- Passed 141 tests and seven numbered CPU notebooks. Also ran Lab 07 in a separate isolated Python process from the notebooks directory with the installed dependencies. The coverage audit passed. This was not a fresh package installation.
- Built 102 book pages and nine recall pages. The opening rendered pixel-identically to the previous edition and the text of pages 1–81 matched. Checked the revised pages in grayscale and separated a crowded summation from the next line by expanding the three exponentials. Pandoc produced matching section counts with 1,577 and 140 formulas. Checked 355 book and 74 recall HTML links.
- Edge printed 84 compact pages with 102 bookmarks. Verified 504 PDF links and 773 HTML links for destination or URL form. At 390 px checked both diagrams, all four packet settings, all 56 recall toggles, wide formula scrolling, exercise navigation and eight jumps from the new recall page. The two most recent recall sheets each fit on one compact page.
- Simulated the local reference targets for both editions and checked specific page round trips. The six private source PDFs were absent locally. Their checksums, the original textbook page renderings, native TeX, external publisher access, remote workflows and learner outcomes remain outside these local checks.

## Next task

Begin M5A with the same two copies of “go”. Draw the full position-by-frequency grid alongside Prince Fig. 12.5’s objective. Change one projection at a time and compare additive and rotary positions under a common shift. Separate invariance of a score from extrapolation of a trained model.

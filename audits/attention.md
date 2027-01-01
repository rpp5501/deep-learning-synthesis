# From memory to attention · Review record

The [reading map](../knowledge/README.md) identifies the selected passages. The hand calculations, diagrams, exercises and notebooks were developed for this chapter. Page numbers below refer to the [chapter PDF](../docs/book.pdf) unless a source is named.

## Mathematical checks

| Question | Check | Limit |
| --- | --- | --- |
| Can row and column conventions be reconciled? | Transpose proof on p. 4, rectangular inputs and a wrong-axis counterexample. | Assumes the same projected values and mask semantics. |
| Does the causal mask preserve arbitrary permutations? | Reverse the sample with a fixed mask and with a transported mask. | The proof uses shared position-free projections. |
| Does attention copy orthogonal inputs? | Two unit vectors, a common growing norm and unequal rates of growth. | The unequal-growth example qualifies the published erratum. |
| What does the printed particle denominator imply? | Checked the rendering of Chemnitz et al., p. 98. The literal reading yields uniform weights. The second output detects this, while the first does not. | The varying-index interpretation remains an [editorial conjecture](../config/errata.json). |
| What does the Euler experiment establish? | Compare successive endpoint estimates and the constant-token recurrence. | These are finite examples. No general convergence theorem is claimed. |
| Can a decoder recover the input from the final state? | Exhibit two messages with the same state and distinct cross-attention readouts. | This proves a collision for the chosen encoder. |
| Can two heads be combined? | Compare their effective coefficients across output coordinates, then perturb one value. | The argument fixes the attention maps and the value path. |
| Why can cached decoding work? | Induct over layers with unchanged prefix inputs, positions, weights and causal visibility. A bidirectional counterexample breaks prefix stability. | Deterministic inference with tokenwise residual, normalization and feed-forward operations. |

## Numerical checks

- [Attention](../tests/test_attention.py) compares outputs and gradients against PyTorch scaled dot-product attention with unequal sequence lengths. It checks both masked and unmasked cases and rejects empty attention rows.
- [Recurrence](../tests/test_recurrence.py) compares automatic differentiation with the unrolled formula for five transition coefficients. It also checks the contribution of an intermediate loss and separates gradients through scores and values.
- [Blocks](../tests/test_blocks.py) compares pre-norm and post-norm outputs and gradients with an independent implementation using PyTorch primitives. Tests include a constant row, different token and head counts, and a residual path with a singular Jacobian.
- [Decoding](../tests/test_decoding.py) compares nine combinations of chunk boundaries and key-value sharing with a full causal pass. The reference uses complex multiplication for the rotations. The [lab](../notebooks/04-decoding.ipynb) isolates a reset position and an incorrectly aligned mask.
- [Sources](../tests/test_sources.py) checks the inventory, locators, correction references, optional file pins and invalid input handling. Bounds checks cannot establish the meaning of a passage.

These CPU examples use double precision. They do not measure accelerator speed, deployment memory, long-context accuracy or training stability.

## Open work

Pages 68-69 now provide a delayed test with fresh dimensions, a masked gradient and a shifted maximum. Record a first attempt before the key. No learner outcomes have been collected. A full source audit and independent mathematical review remain open.

## Second edition

| Result | Evidence | Scope |
| --- | --- | --- |
| Softmax and covariance | pp. 11-14, Lab 01, [example tests](../tests/test_derivations.py) | Centered independent vectors for the trace formula. Finite scores on a fixed visible set for the Jacobian. |
| Euler error | pp. 15-16 and common-state closed form | Smooth identity-projection field at a fixed horizon. Existence uses the local ODE theorem. |
| Recurrent paths | pp. 26-31, Lab 02 | Matrix order, shear, reset counterexample and a two-unit rank reversal. |
| Deletion | pp. 41-43, Lab 03, [ablation tests](../tests/test_blocks.py) | Selective output lies in the shift direction. The zero Pre-LN uniform read depends on the input. |
| Cache | pp. 55-57, Lab 04 | Rate is inherited or checked. Cache identity, layer and input history remain caller responsibilities. The two-layer example omits normalization and MLPs. |
| Exact tiles | pp. 60-67, Lab 05, [tests](../tests/test_tiled.py) | Two-dimensional float32/64 head, fixed support, finite representable intermediates. First-order gradients only. Empty final rows raise. No GPU benchmark or claim about peak memory. |

The [source-first audit](../knowledge/coverage.csv) includes all 51 numbered exercises from Prince 12, Bishop 12 and Aggarwal 8 and 12. It also covers the 19 numbered figures and 20 numbered equations of Prince 12 plus five selected items. Run `python -m scripts.audit --gaps`. The validator can detect a missing member of a declared set or a stale destination. Editorial judgments still require comparing the passages in both directions. The inventory does not count unique concepts or measure total five-book coverage.

## Affine attention handoff · 27 December 2026

Local source snapshot from attention-second-edition at c40474a. Git transport was unavailable. The working copy contains the files retrieved for the build and tests, without upstream history. Both missing public PDF snapshots were rebuilt before the baseline rerun (77 tests passed).

- Pages 5–6 continue ATTENTION/03 using the bias-free example on p. 3. The score-gap proof, shared value shift, two-panel figure, rotation counterexample and practice variant on pp. 17–18 are original. The recall prompt on p. 68 links to the row-sum proof.
- Lab 01 sections 2a–b and the attention tests use CPU float64. Both reads, the mask transpose, wrong-axis failure and all three bias gradients were checked. The table counts are 24 + 30 + 28 + 19 + 12 = 113. The audit now rejects stale totals and part counts.
- All 80 retrieved and added tests and all five labs passed. Portable PDFs have 74 and 7 pages. Pandoc produced 74 and 7 sections. Inspected the spread, practice, solutions and recall in grayscale and the opening at 390 CSS pixels. Long equations scroll on narrow screens. Tectonic could not fetch its uncached bundle. No learner results or independent review.
- The public review links target the attention-second-edition branch. Use the embedded recall pages or keep both HTML files together locally.
- Source check still open. Compare Prince draft 2026-02-08 Eq. 12.2 (printed 208, PDF 222), Eq. 12.4 (210, 224), Eq. 12.6 and Fig. 12.4 (212, 226) against pp. 3–6. Recheck Eq. 12.9 (214, 228) and Bishop Eq. 12.14 (366, 382) for the convention bridge. The original pages were unavailable. All four partial decisions remain partial.

## M2 · Independent heads and encoder budget · 27 December 2026

Local branch based on the file tree of main at a41d504. The original shared-key comparison on p. 34 remains the control. Blocks 11–12 on pp. 45–46 change all three projections in the second head. Its first query is orthogonal to the key perturbation. The second read changes from 23/9 to 13/5. The frozen multihead expansion includes the diagonal identity. Input-dependent weights and normalization limit its scope.

- Lab 03 and tests compare the independent, copied, shared-key and shared-key/value encoders (49, 49, 45 and 43 trainable scalars). The sensor transfer on pp. 47–48 gives 55. Shared recall is on p. 73 and review p. 4.
- Local CPU checks passed. 83 tests, five labs, 95 coverage decisions and 119 passage entries. The initial source-only test lacked the two snapshot PDFs. Both portable PDFs and Pandoc HTML editions rebuilt with 76 and 7 pages or sections. Checked PDF navigation and 312 HTML links. Inspected grayscale pages and 390 px HTML. Wide equations scroll within their own lines.
- Public links now target main. Until this revision is published, the remote PDFs and passage notes still have the previous pagination. Publisher availability, private copies, native typesetting, learner outcomes and independent review remain unverified.
- Source comparisons remain partial. Check Prince Eq. 12.10 (214/228), Figs. 12.6 and 12.7 (215/229 and 216/230), Bishop Exercises 12.6 and 12.16 (404/420 and 406/422), printed/PDF. These are existing inventory locators. The trace, diagram and budget are original. No original pages were available for comparison.
- Next independent task. Derive the alternative multiplier argument for Bishop Exercise 12.1 and connect it to learned temperature in Aggarwal Exercise 12.11. Keep the earlier M1 source checks open.

## Volume II introduction, 27 December 2026

Page 1 now opens with a lost measurement log and a translator choosing a word for a crane. Both examples are original. For editorial context I read the prefaces in [Prince, February 2026](https://astro.caltech.edu/~george/ay119/UnderstandingDeepLearning_02_09_26_C.pdf#page=11) and [Aggarwal, second edition](https://www.charuaggarwal.net/TOC-neuralii.pdf). No new lesson claims or coverage decisions. Private source copies were unavailable.

The PDF outline and HTML Contents retain all lessons. Only pages 1, 68 and 69 changed in extracted PDF text, the latter two in their return links. Checked the grayscale opening, both return footers, PDF outline, first lesson and recall destinations and the HTML opening at 390 px in Edge. Both public builds passed (76 and 7 pages or sections), as did 83 tests, five CPU labs, the 95-item audit and navigation checks (309 HTML links). External availability and native LaTeX remain unchecked. Next, derive the alternative multiplier argument for Bishop Exercise 12.1 and relate it to temperature in Aggarwal Exercise 12.11.

## Compact textbook and interactive study edition, 27 December 2026

Restored the introduction at e516508. Its first page rendered identically to the original in the standard PDF. Shortened lesson setup and grouped comparisons in all five parts and shared recall. The opening value change stays at 10. The slider also tests 6 to 9 as a separate case. The new margin questions and checks are original. The passage map and 95 coverage decisions are unchanged.

- Local checks passed for 86 tests and five CPU labs. The standard book and recall builds have 76 and 7 pages or sections. The navigation check covered 309 HTML links.
- Edge on Windows printed 58 compact pages with 76 bookmarks. Checked 336 PDF links and 511 HTML links for valid destinations or URL form. Inspected the page layouts, grayscale standard pages, narrow HTML at 390 px, all 36 recall toggles and slider outputs at 9 and 16. Wide formulas scroll within their lines. The separate solutions still follow the question sets.
- Publisher access, native TeX, other browsers and learner outcomes remain unverified. Next, connect the alternative multiplier argument for Bishop Exercise 12.1 with learned temperature in Aggarwal Exercise 12.11.

## What a change of temperature can teach, 28 December 2026

The first query still reads 4 after cooling. Equal outside weights cancel the deviations of 2 and 6 about 4, so even a wrong prediction can give zero temperature gradient. With the last value changed to 9, cooling from 1 to 1/2 raises the read from 26/5 to 16/3. For half squared error with target 16/3, the derivative with respect to log temperature at zero is 4 ln(2)/125. Lab 01 and the tests compare the calculation with PyTorch and a central difference. The practice problem changes the middle value instead and reverses the effect.

Page 3 proves the weight bound directly and by a multiplier on the sphere. It distinguishes the boundary of the probability simplex from a finite softmax with several visible keys. The margin check now divides mass 4 by 8 to obtain weight 1/2. Pages 12–13 separate the score Jacobian at a tie from the gradient of the loss through temperature. The compact figure and slider use the same two rows as the lab.

Read the source text for Bishop and Bishop, Exercise 12.1 (403–404, PDF 419–420), Aggarwal, chapter 12 exercise 11 (485, PDF 499), and Prince, problem 12.4 (239, PDF 253). The numerical intervention and loss calculation are original. The proof covers zero weights and the strictly positive case. Page mapping follows the source records. The original page images and private PDF checksums were not independently verified. Two partial decisions moved to extended. The inventory now has 12 complete, 20 extended, 9 consolidated, 21 partial and 33 deferred items. This is the declared scope only.

- Local checks passed for 90 tests, five CPU labs, the 95-item audit, PDF and Pandoc builds (76 and 7 pages or sections) and 311 HTML links. The opening rendered pixel-identically. Standard PDF text changed on pages 3, 12–13, 17–18, 70 and 75. Standalone recall changed on pages 1 and 6.
- Edge produced 58 compact pages and 76 bookmarks. Checked 337 PDF and 513 HTML links for destination or URL form. Inspected grayscale layouts, the figure and slider at 390 px, both wide equations by horizontal scrolling, the 37 recall toggles and the link from page 75 to 13. Native TeX, external link availability, other browsers and learner outcomes remain unchecked.
- Next, reconcile Bishop and Bishop Exercise 12.16 (406, PDF 422) with the small budget in BLOCKS/12. Word embeddings and the main matrices alone give 30,000 × 1,024 + 24 × (4 × 1,024² + 2 × 1,024 × 4,096) = 332,709,888. State the counting conventions before comparing with the approximate 340 million. Exercise 12.6 (404, PDF 420) still needs the shared block diagram and a distinction between frozen and input-dependent mixing.

## Shared projections, changing weights and BERT-Large, 28 December 2026

Pages 45–48 complete the two remaining block exercises in the M2 handoff. The two independent heads still produce (2, 7) before normalization. Holding their probabilities fixed gives (4, 14) at twice the input. Recomputing them gives (104, 490)/33. The first head alone conceals the change. Its outside values balance, just as they did in the opening experiment.

- Bishop and Bishop, Exercise 12.6 (404, PDF 420) and Eq. 12.14 (366, PDF 382). The new block sketch separates the sparse shared value map from its composition with frozen attention. In a horizontal concatenation of token rows, the block from input j to output i is A_ij times the value matrix. The assembled unmasked map generally has no zero blocks. Lab 03 checks the two factors, the assembled map and the two-head residual against direct computation. This distinction is an editorial interpretation of the exercise.
- Exercise 12.16 (406, PDF 422). With 30,000 word pieces the encoder count is 333,557,760. Adding the pooler gives 334,607,360. Counting both tied-output pretraining tasks gives 335,691,058, consistent with the coarse 340M label. The original authors’ rounding convention remains unspecified. The exercise vocabulary is intentional. The lab enumerates shapes without allocating the large model or evaluating it.
- See [Devlin et al., v2, Section 3](https://arxiv.org/pdf/1810.04805v2#page=3), the [original encoder and pooler](https://github.com/google-research/bert/blob/eedf5716ce1268e56f0a50264a88cafad334ac61/modeling.py#L224) and the [decoder and sentence classifier](https://github.com/google-research/bert/blob/eedf5716ce1268e56f0a50264a88cafad334ac61/run_pretraining.py#L240-L299). No official change to either exercise was identified in the July 2025 Bishop corrections.
- Compared Prince Eqs. 12.2, 12.4, 12.6 and 12.10 and the captions and explanations for Figs. 12.2, 12.4, 12.6 and 12.7 with the projections, rectangular softmax, two-head trace and new block sketch. The affine equations apply per head. Transposition changes the direction of concatenation. The worked two-head case sets all attention biases to zero. The figure decisions refer to the mathematical operations described in those passages. Printed pages 208, 210, 212, 214–216 correspond to PDF pages 222, 224, 226, 228–230 in the inventory. We used extracted Drive text and captions. Source page images and checksums remain unverified.
- Nine partial objectives moved to extended and one to consolidated. The 95-item inventory has 12 complete, 29 extended, 10 consolidated, 11 partial and 33 deferred. It covers a selected sample. The passage index has 127 entries. A new check catches stale status totals in the reading map.

Local verification covered 94 tests, all five CPU labs, the coverage audit, 78 book and seven recall pages, Pandoc HTML and 321 navigation links. The opening still renders identically. The compact build has 60 pages, 78 bookmarks, 365 PDF links and 566 HTML links. Checked grayscale spreads and revised the compact breaks to keep the diagrams with their predictions. At 390 px in Edge, checked the input slider at zero, one and two, all 39 recall prompts, and the jumps from recall to pages 46–48. The local source verifier found no private PDFs. Native TeX, remote CI, other browsers and learner outcomes are outside this local evidence.

Next, start M3 with two segmentations of one short corpus. Build reversible token IDs, state the unknown-token rule and compare length against embedding cost. Use Prince Figs. 12.8–9 and keep the corpus for the counting and generation lessons.

## Definitions, 30 December 2026

- Added definitions for the symbols and terms on 140 of the 141 pages, all but the introduction. They live in `config/glossary.json`. No lesson text changed. Every symbol has one meaning per page, apart from the indices i, j, k, n and the differential d where they carry no other meaning.
- The HTML shows them on hover. The optional PDF edition links each symbol to a glossary at the back, and each entry back to its line. Chrome followed both links. PDF pop-ups were tried and dropped, because Chrome fixes their size and color and covers the lines below. Chrome also ignores the form-field tooltips written by `pdfcomment`.
- The private PDF opens book citations in Drive and prints the PDF page under each footer link. Chrome opened a local Bishop copy at PDF page 382 from that number. Drive itself opens at page 1.
- Checked hover, Escape, keyboard focus and a 390 px touch screen in Chrome. The HTML prose and formulas and the standard PDF text match the build before the change, apart from equation numbers.
- The comparison with the sources is in [definitions.md](definitions.md). All cited book and paper pages were read as rendered images.

## Equation numbers and review scope, 30 December 2026

- Numbered all 163 displayed equations in both editions. No page overflowed and no other words changed. The PDFs in `docs/` were rebuilt with the numbers.
- The PDF now sets the limits of a sum inside a line beside the sign. On pages 15, 112, 117, 123 and 140 they hung below it and could touch the next line.
- The source-review digest now covers claims only: manuscript, exercises, passage tables, figures, labs and the scripts that labs import. Renderers and link code are covered by tests and navigation checks. The old digest passed at 5c736e4. All 79 files in the new scope that existed there are byte-identical now. The eightieth, `figures/widgets.py`, holds seven interactive experiments and sixteen image descriptions moved unchanged from two renderers. The earlier rendered review therefore still applies to them.
- The routing chapter arrived from main at a385244, where the old digest also passed. All 86 files of the new scope that exist there are byte-identical here, and `figures/widgets.py` now also holds its queue experiment, unchanged.

## Lesson and source links, 30 December 2026

- Lesson and lab names in the text now link to their target in every edition. The HTML previews the opening paragraph and first formula of a lesson.
- Page numbers in the source notes link to the cited physical page. Compared 72 distinct private link targets with the printed number on the rendered page of the reviewed copies. All agree.
- Drive opened a 51-page public PDF at page 1 from both a `#page` and a `#:0.page` address. A local copy opened at the requested page in Chrome.
- Rebuilt all editions and checked navigation.

## Web edition, 1 January 2027

- Contents now groups the 141 pages under chapter names, marks the current lesson and searches the text. Runs of bullets are real lists. All 38 figures have a description and a fixed size. Each page lists only the passages its own source note cites, and a passage that no page of a lesson cites stays on its first page.
- The only reviewed input that changed is `figures/widgets.py`. The 21 new figure descriptions were compared with the rendered figures and the lesson text beside them. The first experiment can now change any of the three measurements. Raising the middle one to 5 gives 5, 4.33 and 4.20, in agreement with the margin answer of 5 and 4.2. The other seven experiments and sixteen descriptions are unchanged apart from a private scope for each script. No claim from a source changed, so the earlier rendered review still applies and the digest was updated.
- Compared the compact print layout before and after in Chrome. Both have 123 pages and every lesson starts on the same page. The manuscript and the PDFs in `docs/` are untouched.
- Checked search, arrow keys, themes, the first experiment and both kinds of book link at 1280 and 390 px in Chrome on Linux. Edge, Safari, Firefox and a real phone were not tested.
- Measured a proposal to open up the line spacing. Going from 1.43 to 1.54 with smaller inline formulas reduced paragraphs with uneven lines from 24 to 18 of about 600 and made the book 3% longer, so the spacing stays.

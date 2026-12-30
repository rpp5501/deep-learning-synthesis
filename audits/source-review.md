# M1–M5B verification · 29 December 2026

The [ledger](../knowledge/source-review.json) covers 230 passage records across nine parts. The 167 textbook and correction records lead to 71 distinct pages. The 63 paper records lead to 33 pages in 17 preprints. Five more source pages occur only in the coverage inventory. These counts describe the cited material, not the complete contents of the five books.

## Textbooks and errata

The five private books and July 2025 correction sheet matched the edition pins and page counts. Compared printed pages, physical offsets and rendered equations, diagrams and exercise statements. For the detailed results see [M1–M2 and tiles](early-review.md), [M3–M4](middle-review.md), [M5A–M5B](late-review.md) and the [M5B paper comparison](inference.md#source-review). Older audits describe the edition at their original date.

Bishop’s correction sheet pp. 3–5 distinguishes the official output, head, span, history, limiting hypothesis and sequence repairs from our [editorial readings](../config/errata.json). We checked the transposed output on pp. 362–363 and the text corrections on pp. 386 and 390 as well. The correction to Eq. 7.64 leaves the mean index in Eq. 7.59 unresolved. The printed Exercise 12.15 misses a quarter of the probability mass. The sheet corrects its winner only. Lab 06 uses an independent tree. Aggarwal’s correction on physical p. 500 addresses supplementary material.

## Papers

Use the [pinned versions](../knowledge/papers.csv) and the [page-by-page guide](../docs/references.md). The 17 rendered pages already checked for M5B include the shared Shazeer, Ainslie, online normalizer and FlashAttention references. The other 16 rendered pages complete the paper comparison.

| Sources and PDF pages | Decisive comparison |
| --- | --- |
| Vaswani et al. 6, Su et al. 4–5 | A sine and cosine pair admits a linear shift. Transposing the two rotation factors gives the key position minus the query position. A fixed displacement alone does not force decreasing scores. |
| Shazeer 4–5, Ainslie et al. 2 | Retain the query axis when sharing keys and values. M3–M4 append projected current rows. The undeclared input in the incremental pseudocode is discussed in M5B. |
| Milakov and Gimelshein 2–4, Dao et al. 5–6 and 20–21 | Equations 3–4 give the reduction and the two-state operation. Backward recomputation uses the row product of output and upstream gradient. Our tiled case omits dropout. Real-arithmetic equivalence does not prevent intermediate overflow. |
| Devlin et al. 3–4 | Footnote 3 gives the feed-forward width. The masked prediction intervention isolates one replacement case. It does not reproduce the full selection and replacement distribution. |
| Zhang and Sennrich 3, Shazeer on GLU 2, Henry et al. 3 | RMS scaling omits centering. Matching three bias-free maps to two gives two thirds of the old hidden width. A learned scale follows query and key normalization. The probability bound is our calculation. |
| Chen et al. 4, Press et al. 5, Xiong et al. 4–5 | Interpolation rescales positions by old length over new length. A fixed head slope biases signed distance. The pre-normalized stack ends with a separate normalization. The shift proof concerns the raw stream. |

## Coverage

Checked all 95 inventory rows against the declared banks and reviewed coverage-only physical pages 223, 244–245 and 247 in Prince and 319 in Aggarwal. On p. 8, adjacent sums now exhibit the boundary exception in Berlyand and Jabin, p. 130. Keeping the wraparound pair restores cyclic equivariance. This moves the last partial objective to extended. Counts are 16 complete, 50 extended, 10 consolidated and 19 deferred. The [deferred items](../knowledge/coverage.csv) include three image figures and sixteen exercises in recurrent applications and other architectures. They remain outside the delivered scope.


## Integrated verification

- All 232 tests and nine numbered CPU labs passed. The coverage audit and the rendered-source gate passed on the reviewed public inputs. The ledger records all nine parts.
- Rebuilt the full and recall PDFs (130 and 13 pages), both Pandoc HTML editions, local-link PDF variants and the private compact PDF (112 pages) and interactive HTML. Compared all 293 teaching-page source-link occurrences with the pinned physical pages and public destinations. Navigation checks covered 455 and 102 public HTML links, 130 compact bookmarks and 661 PDF and 990 HTML compact links.
- Inspected grayscale contact sheets for every page of the full, recall and compact PDFs, the revised pages at reading size, and checked PDF text bounds. At a 390 px Edge iframe (375 px content width), all three HTML editions fit without document-level horizontal overflow. All 35 full-book figures, the recall figure and all 35 interactive figures loaded and fit; opened the disclosures and exercised all seven interactive controls at minimum, midpoint and maximum, producing three distinct outputs for each.
- Native TeX compilation locally was blocked by the uncached Tectonic bundle and restricted network. The GitHub workflow now also compiles native drafts using pdfLaTeX and uploads them separately from the portable editions. Follow the [workflow runs](https://github.com/rpp5501/deep-learning-synthesis/actions/workflows/book.yml) for the exact main commit and remote result.

## Release boundaries and next milestone

This review establishes the mapped material through M5B. Unmapped chapters of the original books and the nineteen deferred objectives remain outside the delivered scope. Live publisher access, independent learner validation and native TeX layout need separate evidence. The source gate checks the public-input fingerprint, page offsets and dated audit evidence; human comparison with rendered pages remains mandatory. For any later milestone, refresh the relevant records and review against rendered sources and applicable errata before accepting the new fingerprint.

Next: [M5C expert routing](inference.md#next--m5c), beginning with the four-token capacity example.

## Private reader navigation follow-up

The five Drive textbook files and correction sheet matched the six already reviewed edition pins by SHA-256. No source passages, mathematical claims, figures, labs or coverage decisions changed. The compact renderer now resolves each textbook target separately to a private Drive file and its one-based physical PDF page; the public renderer keeps its prior destinations. Verified all 230 passage records with the existing offset checks. The private file-ID map is ignored by Git.

The private compact build produced 112 pages and 130 bookmarks. Checked 727 PDF and 1,282 HTML links, including 104 distinct source targets. The Drive viewer can ignore a PDF page fragment, and the direct PDF-view alternative may download the file. The live viewer opened the Prince file but its rendered page could not be observed during this check; the expanded notes retain the exact physical page so the reader can navigate manually if needed.

At a 1,280 px viewport the resizer started at 320 px, moved to 336 px by keyboard, clamped at 184 and 768 px, and reset to 320 px. A simulated pointer sequence moved it to 470 px and saved the width. At a 390 px viewport the divider disappeared, the contents menu remained usable, and there was no document-level overflow. Inspected the narrower desktop reading layout. Printing retains the annotation layout and hides the divider. The source-review fingerprint is renewed for the checked navigation-only change; the prior rendered content evidence remains valid.

All 235 tests, nine CPU labs, coverage audit, full and recall PDF and HTML builds and navigation checks passed. The rebuilt public PDFs match the tracked editions in text and link destinations on every page; the public reading guide is byte-identical. No public PDF replacement or notebook changes are needed.

## HTML reading themes

Added Light, Dark mode, Nord Grey and Neon to the self-contained full, recall and interactive HTML editions. The palettes affect screen rendering only. Diagram backgrounds remain white; labels, values and original colors are unchanged. The choice is restored from local storage when available. Source passages, notes, page destinations, mathematical content, figures and labs are unchanged, so the existing rendered-source review remains applicable. Checked page offsets and renewed the input fingerprint for the HTML export change.

All 238 tests passed, as did the nine CPU labs and coverage audit. Rebuilt both public PDFs, both HTML editions and the private compact editions. Navigation checks covered 455 and 102 public HTML links, and 727 annotated PDF and 1,282 interactive HTML links across 104 distinct source targets. At 1280 px all four palettes changed the reading colors, preserved figures and fit the document; at 390 px the selector remained usable without page overflow. A reload restored the selected Neon theme. Inspected all three dark palette screenshots. The contrast regression tests check readable text, links and captions against every palette surface. Forcing Dark mode before printing produced the same text and grayscale pixels as the light print on all 112 pages.

## Whole-manuscript edit and M5C · 30 December 2026

Reviewed the published Volume II through M5B, including the longer arguments, practice, delayed assessment and shared recall. Preserved the approved introduction. Revised 26 earlier teaching and practice pages plus four recall pages. The new [routing review](routing.md) accounts for 20 additional passage records and two versioned papers. The ledger keeps the previous dated evidence for the unchanged source claims. This is an editorial pass through the existing manuscript, not a new inventory of all 89 source chapters.

- Attention and recurrence. Checked Prince print 209 / PDF 223, Bishop 380 / 396 and Aggarwal 268 / 284. The slip in the introduction now leads into the receiver’s running totals. Correcting the log still changes the read by .4 and replaying the sensor changes it by .6. Kept the unequal-growth qualification to Bishop exercise 12.3 against errata PDF 5. Recall now gives the exclusion convention for masked scores.
- Blocks and positions. Compared Prince 213–214 / 227–228 and 216 / 230 and Bishop 369–370 / 385–386 against the revised shared-row and residual language. Specified the missing cache assumptions before asking for the budget. Retained the distinction between tying weights and mixing records.
- Tiles. The new envelope question asks what must accompany a partial average. Verified that masses 2 and 3 recover 4 and that a saved inner product suffices for the row reduction. No change to the online or tiled algorithms cited in the prior review.
- Predictions. Compared Prince 217 / 231 and 224 / 238, Bishop 386 / 402 and 406 / 422 and the official sheet pp. 4–5. Six letter occurrences in “go home” use five distinct letters. Greedy deterministically selects AA in our example. Its model probability is .33, below BA at .36. The published BA correction belongs to the textbook example and does not supply our probabilities.
- Decoder, stability and inference. Rechecked the skip path against Bishop 369–370 / 385–386 and the phase convention against 372 / 388. Kept the fourth-message comparison on positions seen in training. Matched the two-list reference and degree-one summary with the existing laboratory calculations. The earlier paper evidence remains applicable to these unchanged calculations.
- The new routing pages distinguish a unit gate, the selected softmax probability and a sampled hard choice. See the dated routing review for the derivative, the counterexample to the auxiliary minimum and all rendered locators. The [next task](routing.md#next--m5d) uses the same records under different masks.

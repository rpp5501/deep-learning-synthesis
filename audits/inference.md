# Inference and long contexts · M5B

Reviewed 28 December 2026. [Pages 104–113](../volumes/02-transformers/inference.tex) return to the readings 2, 4 and 6. Try [the tide gauge](../exercises/inference.tex) on p. 114 before its solutions on p. 115 and the last cell of [Lab 09](../notebooks/09-inference.ipynb). The delayed assessment moves to pp. 116–117. [Recall](../volumes/02-transformers/inference-recall.tex) appears on pp. 129–130 and pp. 12–13 of the review.

## Which comparison should agree?

| Intervention | Fixed reference | What can change |
| --- | --- | --- |
| Store grouped projections once | Repeat the selected projections in an ordinary decoder | Replacing independent projections changes parameters |
| Read a latent row before expansion | Expand the same linear factors first, with the original scale | Constraining the joint rank or inserting a key rotation can change scores |
| Change tile widths | Same scores, support and normalization | Arithmetic order and workspace |
| Hide pairs | Dense softmax with precisely that mask | The support and the denominator relative to a full causal read |
| Accumulate feature products | Explicit causal matrix for the same features | Truncating the exponential changes the kernel |
| Normalize positive Gaussian votes | Dot product with key norm penalty and matching bandwidth | Plain dot products can drop a decisive bias |

At the three keys 0, log 2 and log 4, the queries 1 and −1 read 34/7 and 22/7. A change of (1, −2, 1) in the readings sums to zero and has zero inner product with the keys. Thus both degree-one value sums are unchanged. The two exact reads both rise by 1/7. The interactive solution lets the reader vary this change while inspecting both outputs. No general lower bound on other compression schemes follows.

## CPU evidence

PyTorch 2.9.1+cpu in float64 with seed zero, no training and absolute comparison tolerance 1e−10. The four input IDs are START, go, go and home. Hold the model width at eight, the hidden width at sixteen and depth at two. Choose the first K and V projection of each contiguous group. This defines a reproducible experiment separate from mean pooling and uptraining. Compare within a head count. The two-head and four-head controls have different head widths.

| Query heads | KV groups | Cache bytes | Largest logit error vs tied reference | Largest logit change vs original |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 2 | 1024 | 2.78e−16 | 0 |
| 2 | 1 | 512 | 3.33e−16 | 0.280707 |
| 4 | 4 | 1024 | 2.78e−16 | 0 |
| 4 | 2 | 512 | 3.33e−16 | 0.259965 |
| 4 | 1 | 256 | 2.50e−16 | 0.542559 |

The [grouped decoder](../scripts/grouped.py) keeps compact K and V projections and reuses the existing position, residual and readout path. The lab checks all eight partitions of four tokens. The [tests](../tests/test_grouped.py) also cover all 16 partitions of five tokens, physical storage, invalid inputs and an unequal-read witness. Start a fresh cache for each model. Tensor shapes cannot identify another model's results. [Lab 04](../notebooks/04-decoding.ipynb) compares the same rotated reads using 3,136 versus 6,272 bytes for projected lists.

- The [latent and feature checks](../tests/test_compression.py) include gradients. The lab reproduces both three-record reads after absorption. Replacing the original divisor by the latent-width divisor changes 34/7 to about 4.629. The separate rotation witness tests the obstruction. This is a content-only reference plus a derivation of the decoupled score, not a trained DeepSeek model.
- [Lab 05](../notebooks/05-tiles.ipynb) checks all widths from one to three. Hiding one pair increases the last read by 10/21. The eight-row masks in Lab 09 have 36, 21 and 26 permitted pairs. Dense masks verify semantics only. There is no fused sparse implementation or latency measurement.
- For a degree-one kernel the last read is 4.545845. Degree three gives 4.823359. At degree sixteen the maximum discrepancy from the exact causal reads in this example is below 1.3e−13. The explicit matrix, stacked prefixes and one-state recurrence agree for each chosen degree. Accuracy depends on the input range.
- At the two botanical prototypes the Gaussian danger vote is 0.880797 against 0.5 for plain dot products. Adding a bias of 0.8 to the safe score makes normalization change the winner. Image counts include only the two attention products. The single relay, window and channel comparisons do not estimate a full model's cost.

## Source review

Compared all [30 M5B records](../knowledge/inference.csv) with 25 distinct rendered pages on 29 December 2026. These include seven pages from three textbooks and one page of errata. The other 17 pages come from eight [versioned papers](../knowledge/papers.csv). All five private textbook files and the correction sheet matched their recorded SHA-256 digests and page counts. Only the sources cited in M5B received this page comparison. The supplementary implementation informed the order of the walkthrough.

| Book pages | Records | What the sources establish and what the lesson changes |
| --- | ---: | --- |
| 104–106 | 9 | The July 2025 errata (p. 4) correct two indices in Bishop & Bishop’s Algorithm 12.2 (p. 368). The output list ends at token N and the concatenation at head H. Shazeer (pp. 4–6) keeps separate queries. Ainslie et al. (pp. 1–2) pool projections and continue training. Lab 09 selects the first projection and freezes it to isolate storage. |
| 107–108 | 4 | Bishop & Bishop (p. 368) discuss the two successive value and output maps. The DeepSeek-V2 paper (pp. 7–9) gives the joint factors, rotary branch and cache count. Transposing to row vectors leaves the content divisor unchanged. A rotary key of width $d_R$ adds $d_R$ entries per token per layer. The score divisor becomes $\sqrt{d_k+d_R}$. |
| 109 | 3 | Milakov and Gimelshein (p. 3) rescale the running mass. Dao et al. (pp. 5–6) also rescale the output contribution. Theorem 2 counts memory transfers. The block mask begins in §3.3. The CPU example counts temporary entries. |
| 110 | 3 | Prince (p. 228, Fig. 12.15) and Beltagy et al. (pp. 3–4) distinguish gathering rows from broadcasting columns. Longformer uses symmetric global access. Pinning key zero in our causal window adds five pairs and reveals no future key. |
| 111 | 5 | Prince (pp. 238–239) supplies the image setting and problems 12.8 and 12.9. Ding et al. (pp. 6–7) separate spatial windows from channel groups. The equal budget at width 16 counts only the score and value products. The single relay is our comparison. |
| 112 | 4 | Aggarwal’s network (pp. 216–217) allows an output bias. Exercise 10 (p. 485) asks how sampled centers act as keys. The normalized vote assumes common bandwidth and positive total mass. Katharopoulos et al. (p. 3) give the feature factorization. |
| 113 | 2 | Prince’s problem 12.10 (p. 239) motivates changing the similarity. Katharopoulos et al. (p. 4, equations 8–12) give the causal sums. The Taylor features and the two histories on pp. 114–115 test the limits of that particular summary. |

**Editorial reading.** Shazeer's incremental examples on pp. 4 and 6 use an undeclared `M` in the new key and value projections. We interpret this as the current input `x`. The [grouped implementation](../scripts/grouped.py) projects the current normalized rows before appending them. This is our reading of the pseudocode.

The [reading guide](../docs/references.md#inference-01) now gives ten more precise locators. Checked all 30 destinations in the published PDF and in a local-link build in memory, including the physical page offsets for the private books. Checked the two recall pages against the same records. Publisher links can open a chapter shared by several entries. The index supplies the page within it.

Prince Fig. 12.15 and problems 12.8 and 12.9 move from deferred to extended. Aggarwal Ch. 12 Ex. 10 moves from partial to extended. The [inventory](../knowledge/coverage.csv) has 16 complete, 49 extended, 10 consolidated, 1 partial and 19 deferred objectives out of 95. The remaining partial objective is the boundary treatment in Berlyand and Jabin, Definition 11.6.1. The passage index contains 230 entries. Neither inventory covers every passage of all five books.

## Original local checks · 28 December 2026

- All 226 tests, the nine CPU labs, the source coverage audit, portable PDFs, Pandoc HTML and navigation checks passed. The first 103 pages have the same extracted text as the M5A snapshot. The introduction has identical rendered pixels at default resolution. Checked layout in grayscale and simulated private link placement without distributing private material.
- The book and review have 455 and 102 checked HTML links. The 112-page compact PDF has 130 bookmarks. The compact build checked 661 PDF and 990 HTML links. Inspected diagrams and checked all five slider positions, 76 answer disclosures, recall jumps, horizontal formula scrolling and question links at 390 px in Edge.

## Verification follow-up · 29 December 2026

The [original push](https://github.com/rpp5501/deep-learning-synthesis/actions/runs/52451629176) stopped after 225 passes and one failure. PyTorch 2.16.0+cpu rejects zero epsilon in training-mode BatchNorm. The [test fix](https://github.com/rpp5501/deep-learning-synthesis/commit/4edba08cb52c2f64a3d7bc8bbc0069eb050a8645) checks the exact zero-epsilon result on both axes against population moments with correction zero. The native comparisons still run at 0.00001 and 0.25. The normalization code and lesson are unchanged.

All 227 tests, all nine CPU labs and the coverage audit passed locally and in the [successful push run](https://github.com/rpp5501/deep-learning-synthesis/actions/runs/52566394071). The runner built 130 book pages and 13 review pages, checked both HTML editions and navigation (455 and 102 HTML links), and uploaded all four files. After refining the ten locators, we reran the local suite, labs, coverage, PDF, Pandoc and navigation checks. The regenerated guide matched the tracked index. Both PDFs retained identical text and link destinations throughout. The M5B lessons, practice, solutions and recall also matched pixel for pixel at the default render scale. The compact build checked 661 PDF and 990 HTML links.

Private delivery, native TeX layout, live publisher access, independent mathematical review and learner outcomes remain separate checks.

## Next · M5C

Start with four tokens and two feed-forward experts. Give both experts room for two tokens, send three first choices to one expert, and predict which token loses its update under a stated dispatch order. Compare dropping, a second choice and an unconstrained reference. Keep residuals explicit. Count active and stored weights separately, then test load balance and the effect of permuting the batch.

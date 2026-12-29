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

The [30 passage records](../knowledge/inference.csv) include the corrected Bishop & Bishop head index, Prince's interaction patterns and two image problems, Aggarwal's RBF construction and classifier exercise, and [versioned primary papers](../knowledge/papers.csv). The figure and paired examples distinguish a row that gathers from a column that broadcasts. The supplemental DeepSeek implementation informed the order of the tensor walkthrough. The paper is the reference for the architecture. Checked the original Drive text, captions and July 2025 correction sheet. The source verifier found no local source PDFs. A fresh checksum and complete rendered-textbook comparison remain open.

Prince Fig. 12.15 and problems 12.8 and 12.9 move from deferred to extended. Aggarwal Ch. 12 Ex. 10 moves from partial to extended. The [inventory](../knowledge/coverage.csv) has 16 complete, 49 extended, 10 consolidated, 1 partial and 19 deferred objectives out of 95. The remaining partial objective is the boundary treatment in Berlyand and Jabin, Definition 11.6.1. The passage index contains 230 entries. Neither inventory covers every passage of all five books.

## Local verification

- All 226 tests, the nine CPU labs, the source coverage audit, portable PDFs, Pandoc HTML and navigation checks passed. The first 103 pages have the same extracted text as the M5A snapshot. The introduction has identical rendered pixels at default resolution. Checked layout in grayscale and simulated private link placement without distributing private material.
- The book and review have 455 and 102 checked HTML links. The 112-page compact PDF has 130 bookmarks. The compact build checked 661 PDF and 990 HTML links. Inspected diagrams and checked all five slider positions, 76 answer disclosures, recall jumps, horizontal formula scrolling and question links at 390 px in Edge.
- Local evidence does not establish remote CI or private delivery, native TeX layout, live publisher availability, independent mathematical review or learner outcomes.

## Next · M5C

Start with four tokens and two feed-forward experts. Give both experts room for two tokens, send three first choices to one expert, and predict which token loses its update under a stated dispatch order. Compare dropping, a second choice and an unconstrained reference. Keep residuals explicit. Count active and stored weights separately, then test load balance and the effect of permuting the batch.

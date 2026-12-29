# M5A and M5B · 29 December 2026

Reviewed the 130-page edition, pp. 92–115 and 127–130, against the shared manuscript, exercises, solutions, six figure generators and CPU Labs 08–09. The page numbers below pair the printed page with its physical PDF page. This review covers textbook evidence. The [M5B audit](inference.md#source-review) records the separate comparison with eight papers.

## Position and stability

All 14 textbook entries in the [stability map](../knowledge/stability.csv) were checked on 12 distinct rendered pages.

| Lesson pages | Rendered original | Result |
| --- | --- | --- |
| 92–93 | Prince 213–214 / 227–228 and 236 / 250, Bishop & Bishop 372–373 / 388–389 | Figure 12.5 puts tokens in columns. The book transposes them, reverses the sine and cosine order of Eq. 12.25 and keeps the paired rates. Prince’s Eq. 12.17 leaves positions out of the values, allowing fixed tags to reveal the changed odds. |
| 95 | Bishop & Bishop 369–370 / 385–386 | Equations 12.20–23 place normalization on opposite sides of each addition. A common row shift survives a deterministic pre-normalized branch by induction. The correction to the paragraph on p. 369 concerns the range of the output map and leaves these equations intact. |
| 96–97 | Aggarwal 281–282 / 297–298 and 304 / 320 | Three records directed readers to physical pages 295–296, on recurrent gradients. Corrected both links to §8.3.1 and the additional reference to Eq. 8.7. The [round-trip tests](../tests/test_references.py) now check both lessons. Exercise 9 asks about refitting. The experiment holds regression targets fixed, uses population moments and fits only the affine coefficients. |
| 99 | Bishop & Bishop 404–405 / 420–421 | Exercise 12.8 spans two pages. Conditional uniformity gives a mean squared projection of 1/D. The copied-key example shows why uniform marginals alone fail. The July 2025 correction on p. 404 applies to Exercise 12.3. |

Recomputed the quarter-turn scores, the normalization example and the 17-key probability cap. At scale ln 2 the maximum is 1/5. Scale ln 4 first permits 1/2. The gate at zero with signal four has partial derivatives 2 and 0. The equal-budget gated width is 20 for the 30-unit example. The voyage solution uses seven new targets. Lab 08 reproduced 6.671838 and 7.228172 nats on these targets despite the fall in overall mean loss.

## Inference and long contexts

Rechecked the [inference map](../knowledge/inference.csv) against Prince 228 / 242 and 238–239 / 252–253, Bishop & Bishop 368 / 384 and July 2025 errata p. 4, and Aggarwal 216–217 / 232–233 and 485 / 499. The official corrections distinguish the final output token from the final head. The pinned column retains causality. The single relay and the common-width Gaussian with normalized votes are explicitly constrained examples. Aggarwal’s correction on physical p. 500 concerns supplementary information in the front matter.

Lab 09 reproduced both opposite reads, every four-token packet split, the 36, 21 and 26 visible pairs and the equal degree-one summaries whose exponential reads differ by 1/7. The worked deletion condition requires strictly positive mass on the deleted key and on the remainder. The exercise budgets are 1536 and 768 bytes. These are payload counts. Timing and trained-model quality remain unmeasured.

The local review ran both labs, 83 selected model and link tests and eight figure tests. The reference-index and public-PDF suite belongs to the integrated rebuild. No coverage status changes follow from fixing page destinations. These checks do not establish learner outcomes or constitute an independent external mathematical review.

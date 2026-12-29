# M3 and M4 · Rendered source review

29 December 2026. Compared book pp. 70–91 and 125–126 with 37 textbook records across 29 distinct rendered pages, plus the two correction records on pp. 4–5 of the July 2025 Bishop & Bishop sheet. The four Shazeer records on preprint pp. 4–5 fall under the separate paper review. The [M3](../knowledge/predictions.csv) and [M4](../knowledge/transformer.csv) tables give the physical PDF offsets. The page numbers below are printed numbers.

| Book | Original pages | Checks |
| --- | --- | --- |
| 70–72 | Prince 217, 219. Bishop & Bishop 378–379, 405 | The pair merge is in Fig. 12.8. Section 12.5.1 starts on the next page. Transposing the lookup selects rows. Four ordinary occurrences of “go” yield two eligible histories before STOP is introduced. Corrected trigram context uses both preceding tokens. |
| 73–75 | Prince 222–224. Bishop & Bishop 383 | Eq. 12.15 factors a fixed string. We extend it by appending STOP. Eight of nine cells score. The fitted row gives six bits in all. Three equal prefixes with distinct labels cost at least three times the log of three in nats. |
| 76–77 | Bishop & Bishop 380–381, 386, 405–406 | Checked recurrent feedback, sampling and the two-step search below. |
| 78–79 | Prince 220–221, 226–227, 239. Aggarwal 271, 304 | Prince’s cross-attention diagram has source keys by target queries. We transpose and scale to get three rows and two columns. Checked the hidden-label intervention, transfer heads, paired training and target-only scoring after the separator. |
| 82–83, 86 | Prince 215–216. Bishop & Bishop 369–370, 383 | Followed the head concatenation, both pre-normalized branches and vocabulary map. Prince’s Fig. 12.7 normalizes after addition. A scalar recomputation gave residual variance 2.796863 and logits (1.343952, 0.541721, −0.695411). |
| 84–85 | Aggarwal 443–444, 485. Prince 236 | The prefix adaptation yields 4/5 and 3/7 on opposite sides of 3/5. Eq. 12.17 moves queries and keys together. Query-only and value changes are controls. |
| 87–89 | Bishop & Bishop 384. Prince 239. Aggarwal 485 | Checked the causal shift, append proof and dependence on unchanged history. The fifth query uses 160 scalar multiplications across the heads and layers for scores and mixing alone. |

## Two different trees

The [official correction](../config/errata.json) identifies BA as the largest entry of Exercise 12.15. There is a separate problem. Reading the first token by column, the printed entries sum to 0.75. Even if we rescale them, B starts with probability 13/15 and A follows B with probability 8/13. Greedy search also returns BA. The intended distribution cannot be recovered from this correction alone.

The book’s independent tree gives greedy AA and joint winner BA. The [regression test](../tests/test_predictions.py) now derives the first choice from the marginals, recovers the conditional choice and checks the crossover at 18/29.

## Exercises and code

- Recomputed the refitted bigram and prefix probabilities (1/9 and 1/4), the two averaging rules (13/18 and 3/4 bits per token), the geometric tail and the repair-code interval (1/2, 4/5). [Lab 06](../notebooks/06-predictions.ipynb) now checks the survival bound and the immortal loop. Its masked encoder uses a dedicated input distinct from UNK, while the decoder still predicts three classes.
- Rechecked the five-query transfer case. The offset mask admits 50 pairs against 15 with the faulty triangle. The final 6,912 bytes include 2,880 new bytes. Removing the active unit exposes the normalized first residual. A common logit shift preserves probabilities. [Lab 07](../notebooks/07-transformer.ipynb) passed the headwise reference, gradient, eight partition and edited-prefix checks.
- Both CPU labs and 38 tests across the two model test modules and source checks passed locally. This review covers the cited passages and the worked examples. It provides no independent learner or deployment evidence.

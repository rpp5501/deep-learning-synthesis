# Definitions against the sources, 30 December 2026

`config/glossary.json` holds 780 symbol entries and 111 term entries for 140 of the 141 pages. Only the introduction has none. It uses no symbols.

## Books

Read every book page cited in the ten passage tables as a rendered image, then compared the entries that take a name, shape, axis or rule from it. That is 21 pages of Prince, 25 of Bishop and Bishop, 20 of Aggarwal, two of Berlyand and Jabin, and two of the chapter by Chemnitz, Engel, Kuehn and Kuntz in Bülte et al. Also read pages 4 and 5 of the July 2025 Bishop errata.

| Topic | Rendered evidence | Result |
| --- | --- | --- |
| Attention arrays, row and column layouts | Prince Eqs. 12.2 to 12.9. Bishop Eqs. 12.2 to 12.14 and Algorithm 12.1 | Agree after transposing |
| Heads and output projection | Bishop Eqs. 12.15 to 12.19, Fig. 12.7. Errata p. 4. Aggarwal p. 451 | Agree |
| Layer normalization, Pre-LN and Post-LN | Bishop Eqs. 7.58 to 7.60 and 12.20 to 12.23. Prince Eq. 12.13. Aggarwal Eq. 8.7 | Agree. Eq. 7.59 keeps the editorial reading in Blocks 04 |
| Positions | Prince Fig. 12.5 and Eq. 12.17. Bishop Eqs. 12.24 to 12.25 | Agree. The lessons put the cosine first |
| Recurrence, LSTM and GRU | Aggarwal pp. 268 to 293. Bishop Figs. 12.13 to 12.14 | Agree. Our bundled matrix lists the forget gate first, Aggarwal the input gate |
| Attention with a decoder state | Aggarwal Eqs. 12.2 to 12.7. Prince Fig. 12.14 | Agree |
| Language models and decoding | Bishop Eqs. 12.28 to 12.34 and Exercise 12.15 with its erratum. Prince Eqs. 12.14 to 12.15 | Agree |
| Radial kernels | Aggarwal Eq. 6.1 | Agree |
| Expert routing, hard and soft reads | Prince Eq. 12.13 and Fig. 12.12. Bishop p. 362. Aggarwal p. 440 and p. 485, Exercise 1 | Agree. The books have no router, so its entries rest on the two papers |
| Chain rule and equivariance | Berlyand and Jabin Eqs. A.6 to A.8 and 11.42 to 11.45. Chemnitz et al. Eqs. 3.6 and 3.50 | Agree. Ours reorders tokens, theirs shifts a matrix |

Six entries were wrong or too narrow and have been corrected.

- A head was said to have its own keys and values. With grouped or multi-query attention several heads share them. Those pages now say so.
- The cache was described as keys and values. In Inference 05 it holds a latent row and a rotated key.
- An embedding was described as belonging to a token on a page that discusses position embeddings. That page no longer marks the word.
- Top one was said to send each row to its first choice, and an expert to serve the rows chosen for it. A full expert may turn a row away. Both entries now allow for that.
- Word pieces were placed between letters and words. Prince's Fig. 12.8 also yields single letters and whole words.

Entries for original examples, such as the sensor messages and the hand-set decoder, have no counterpart in a book. They were compared with the lesson text only.

## Papers

Read the cited sections of all 19 papers in the versions listed in `knowledge/papers.csv`, as extracted text and not as rendered pages. No entry disagreed. In that text Eq. 3 of the online softmax paper (1805.02867v2) was unreadable. Eq. 4, which the merge rule uses, was readable.

Open: compare the entries taken from papers with rendered pages. They cover rotary positions, shared and latent keys, tiles, RMSNorm, SwiGLU, scaled cosines, interpolation, linear attention and expert routing. Until then the ledger says `compared with books`, and `python -m scripts.source_review` exits with an error that names the papers.

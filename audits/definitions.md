# Definitions against the sources, 30 December 2026

`config/glossary.json` holds 780 symbol entries and 112 term entries for 140 of the 141 pages. Only the introduction has none. It uses no symbols.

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

Downloaded all 19 papers from arXiv in the versions listed in `knowledge/papers.csv`. The page counts match that list. Read every cited page as a rendered image, 39 in all, beside the entries of the lessons that cite it.

| Topic | Rendered evidence | Result |
| --- | --- | --- |
| Positions and rotation | Vaswani p. 6. Su Eqs. 12 to 16. Press p. 5. Chen Eq. 4 | Agree. Su numbers the rates from one, the lessons from zero |
| Shared and latent keys | Shazeer 2019 pp. 4 to 6. Ainslie Fig. 2. DeepSeek-V2 Eqs. 9 to 19 and Table 1 | Agree. DeepSeek writes tokens as columns, we write rows |
| Online softmax and tiles | Milakov and Gimelshein Algorithm 3, Eqs. 3 and 4. Dao Algorithms 1, 3 and 4 | Agree. Dao stores the normalized output, the lessons store the shifted value sum |
| Normalization, gates and cosines | Xiong Table 1. Zhang and Sennrich Eqs. 3 and 4. Shazeer 2020 Eqs. 5 and 6. Henry Eq. 5 | Agree |
| Windows | Beltagy pp. 3 and 4, Fig. 2. Ding pp. 6 and 7, Eqs. 2 and 3 | Two entries corrected |
| Linear attention | Katharopoulos Eqs. 4 to 12 | Agree |
| Expert routing | Shazeer 2017 Eq. 1. Fedus Figs. 2 and 3, Eqs. 1 to 6 | Agree. The router bias and the rounding are ours |
| Hidden sizes and word pieces | Devlin pp. 3 and 4 | Agree. Their H is a width, ours a number of heads |

The two corrections:

- A window was described as the nearest positions. In Inference 08 it is one of several blocks that do not overlap, as in Ding, so a neighbor across the boundary stays hidden.
- Each further layer was said to extend the reach by one window. Our width counts the current position, so the gain is the width minus one. Beltagy counts half the width on each side and gives the reach as layers times width.

The ledger now says `compared with sources`. A changed entry needs a new comparison before its digest is updated.

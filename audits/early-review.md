# Attention through tiled attention, 29 December 2026

## Evidence

Compared the textbook and errata records in the five passage tables with the rendered originals. The 103 records occupy 50 distinct physical pages. The 24 paper records belong to the separate paper review.

| Table | Book and errata rows | All rows |
|---|---:|---:|
| attention | 28 | 28 |
| recurrence | 30 | 30 |
| blocks | 36 | 38 |
| positions | 7 | 19 |
| tiles | 2 | 12 |

Physical PDF pages are one-based. The passage tables identify printed pages, locators and corresponding lessons.

- Aggarwal 284, 289-290, 295, 302-304, 309, 320, 457-459, 465, 499. Physical 295 is printed 279. The offset changes later in the book.
- Berlyand and Jabin 139, 153. Bülte volume, Chemnitz et al., 82 and 111.
- Bishop and Bishop 246, 378-379, 382-387, 390, 396-398, 400, 406, 419-422. July 2025 errata 4-5.
- Prince 222, 224-230, 240-241, 253. Also inspected 223, 236-237, 247 and 250 for coverage outside the passage tables. Equation 12.15 factors a fixed sequence. Scoring STOP extends this to a specified ending.

## Mathematical and editorial checks

- Attention. Recomputed the three reads (4, 4.4, 4.5), checked the Jacobian against the five-key exercise, and separated convergence of weights from convergence of outputs in Bishop exercise 12.3. Chemnitz et al. Eq. 3.50 gives uniform weights on a literal reading. The proposed repair remains editorial.
- Recurrence. Traced local and carried losses, the detached boundary and the difference between a direct gate derivative and total sensitivity. Corrected the link back to the attention calculation.
- Blocks. In Bishop exercise 12.5 the head output already includes the values. The factor before X in Eq. 12.42 must instead have shape N by N. Marked this as an editorial reading. Checked the rank obstruction, two-head ablation, normalization and tied parameter counts. Clarified the transpose and the query subset used for comparison.
- Positions. The third read changes from 66/13 to 60/13 when the last query and key positions are reset. Checked the append mask and cache ratios. Clarified where Prince's discussion moves from absolute to relative positions.
- Tiles. Checked rebasing, empty masks and gradients. Two identical float32 values of 2e38 with equal logits have a representable mean but overflow the unnormalized sum. The implementation now rejects that intermediate result. Regression cases cover both one tile and a merge.

Inspected 21 figure regions in the existing book PDF against their calculations, including the recurrent gradient arrows, block transpose, rotation pairs and tiled summaries. The integrated rebuild and layout review are separate. The six local test modules for attention, recurrence, blocks, derivations, decoding and tiled attention passed 78 tests. These checks cover the mapped passages and selected calculations. They establish neither exhaustive coverage of the source chapters nor independent learner validation.

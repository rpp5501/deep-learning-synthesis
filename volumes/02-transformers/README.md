# II · Sequence models and transformers

## From memory to attention

Read the [chapter](../../docs/book.pdf) or the [recall sheets](../../docs/review.pdf). The four parts share a three-record example. Each adds one way to distinguish mechanisms that can produce the same number.

| Part | Manuscript | Practice and solutions | Recall |
| --- | --- | --- | --- |
| 1 | [Single-head attention, symmetry and dynamics](attention.tex) | [Attention](../../exercises/attention.tex) | [Two sheets](recall.tex) |
| 2 | [Recurrence, additive scores and rectangular cross-attention](recurrence.tex) | [Recurrence](../../exercises/recurrence.tex) | [One sheet](recurrence-recall.tex) |
| 3 | [Multiple heads, projection, residuals and normalization](blocks.tex) | [Blocks](../../exercises/blocks.tex) | [One sheet](blocks-recall.tex) |
| 4 | [Positions, rotary scores and cached decoding](positions.tex) | [Decoding](../../exercises/positions.tex) | [One sheet](positions-recall.tex) |

The [labs](../../notebooks/) follow the same order. See the [reading map](../../knowledge/README.md) for page references and the [review record](../../audits/attention.md) for what has been checked.

## Next chapter

Start with a single query whose scores arrive in chunks. Derive a stable running maximum, denominator and weighted sum. Use them to recover exact softmax attention without storing the entire score matrix. Compare against the dense calculation on uneven tiles, extreme scores and partially masked rows. Treat memory accounting separately from measured hardware performance.

## Later work

Study latent attention, routing, graph attention, multimodal models and transformer dynamics. Verify paper versions and experimental conditions before drawing performance conclusions.

# II · Sequence models and transformers

## From memory to attention

Read the [chapter](../../docs/book.pdf) or the [recall sheets](../../docs/review.pdf). The four parts and the chapter on tiling share a three-record example. Each adds one way to distinguish mechanisms that can produce the same number.

| Part | Manuscript | Practice and solutions | Recall |
| --- | --- | --- | --- |
| 1 | [Single-head attention, symmetry and dynamics](attention.tex) | [Attention](../../exercises/attention.tex) | [Two sheets](recall.tex) |
| 2 | [Recurrence, additive scores and rectangular cross-attention](recurrence.tex) | [Recurrence](../../exercises/recurrence.tex) | [One sheet](recurrence-recall.tex) |
| 3 | [Multiple heads, projection, residuals and normalization](blocks.tex) | [Blocks](../../exercises/blocks.tex) | [One sheet](blocks-recall.tex) |
| 4 | [Positions, rotary scores and cached decoding](positions.tex) | [Decoding](../../exercises/positions.tex) | [One sheet](positions-recall.tex) |

The [labs](../../notebooks/) follow the same order. See the [reading map](../../knowledge/README.md) for page references and the [review record](../../audits/attention.md) for what has been checked.

## Longer derivations

- [Which biases change a read?](attention.tex) continues Attention 03 on pages 5–6. Lab 01 tests the key axis with two queries and three records.

- [Scores and dynamics](attention-depth.tex) covers covariance, the softmax spectrum, learned temperature with a zero-gradient control, independent permutations and a fixed-horizon Euler bound.
- [Recurrence](recurrence-depth.tex) tracks vector gradients, reset placement and nonlinear score rankings.
- [Blocks](blocks-depth.tex) follows head deletion through normalization and derives the Jacobian. Pages 45–48 trace two independent heads through both Post-LN branches and distinguish the shared value projection from input-dependent mixing. [Lab 03](../../notebooks/03-blocks.ipynb) counts a 49-parameter encoder, doubles the input and counts the arrays in BERT-Large with and without its prediction heads.
- [Decoding](decoding-depth.tex) covers rotary frequencies, masked gradients and copying costs.

## Exact attention in tiles

Read [the chapter](tiles.tex) alongside [Lab 05](../../notebooks/05-tiles.ipynb). Derive a two-scalar and one-vector summary for each query, merge tiles, reconstruct gradients and compare with a changed kernel. Then try [the exercises](../../exercises/tiles.tex). The [extra recall pages](depth-recall.tex) cover the longer arguments and tile invariants.

## From tokens to predictions

Start with [three messages](predictions.tex) on pages 70–79. Build a vocabulary, fit a bigram, construct a padded batch and compare the loss of a causal decoder on the same split. Draw a sample, check the cache, then change what is visible to an encoder and a translator. [Lab 06](../../notebooks/06-predictions.ipynb) runs on a CPU. Try the [repair log](../../exercises/predictions.tex) before checking [recall](predictions-recall.tex). The [review](../../audits/predictions.md) records assumptions, checks and open work.

## A working decoder

On [pages 82–89](transformer.tex) trace a fixed prediction through two heads and both residuals. Train two blocks, send four inputs in eight different ways and correct the first word. Which cache entries change before the model reads the correction? Attempt the [weather station problem](../../exercises/transformer.tex) before the last cell of [Lab 07](../../notebooks/07-transformer.ipynb). Use [recall](transformer-recall.tex) to reconstruct the calculation. The [audit](../../audits/transformer.md) records numerical evidence and limits.

## Position and stability

On [pages 92–101](stability.tex) move two copies of “go” along the same row. Can both scores change while the read stays fixed? Follow the same decoder through a change of coordinates, normalization and gating. In [Lab 08](../../notebooks/08-stability.ipynb), check which part of a longer message benefits when the rotary angles are halved. Try the [problems](../../exercises/stability.tex) before the [recall sheets](stability-recall.tex). The [review](../../audits/stability.md) records the controls and limits of the comparisons.

## Inference and long contexts

On [pages 104–113](inference.tex) let two heads consult the same three readings. Trace how many lists, scores and visible pairs survive grouping, latent compression, tiling and windowing. Compare Gaussian votes and polynomial features. Attempt [the tide gauge](../../exercises/inference.tex) before transmitting the two histories in [Lab 09](../../notebooks/09-inference.ipynb). Use [recall](inference-recall.tex) to reconstruct both budgets. The [review](../../audits/inference.md) separates equivalences from changes of model.

## Conditional computation

Hand four readings to two experts on [pages 116–123](routing.tex). Each expert has two places. Which slip returns unchanged? Trace a second choice and try every arrival order in [Lab 10](../../notebooks/10-routing.ipynb). Compare the loss of a mean with the mean loss before attempting [the ferry problem](../../exercises/routing.tex). Rebuild the gradient from [recall](routing-recall.tex). The [review](../../audits/routing.md) records the assumptions and the counterexample to a proposed minimum.

## Vision, graphs and multimodality

[8 · Vision transformers](../../docs/vision.md) · [9 · Graph neural networks](../../docs/graphs.md) · [10 · Multimodal transformers](../../docs/multimodal.md)

The same four readings sit on a card, exchange messages along a path and answer two words. Change one boundary, one edge and one key in Labs 11–13. See the [source audit](../../audits/structures.md).

## Transfer

Attempt the [fresh case](../../exercises/transfer.tex) after a day away. Record the predicted mask, derivatives and ablation before turning to the key.

## Later work

Check the combined editions before continuing to dynamics and reliability. Verify paper versions and experimental conditions before drawing performance conclusions.

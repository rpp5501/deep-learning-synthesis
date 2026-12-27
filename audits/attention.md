# From memory to attention · Review record

The [reading map](../knowledge/README.md) identifies the selected passages. The hand calculations, diagrams, exercises and notebooks were developed for this chapter. Page numbers below refer to the [chapter PDF](../docs/book.pdf) unless a source is named.

## Mathematical checks

| Question | Check | Limit |
| --- | --- | --- |
| Can row and column conventions be reconciled? | Transpose proof on p. 4, rectangular inputs and a wrong-axis counterexample. | Assumes the same projected values and mask semantics. |
| Does the causal mask preserve arbitrary permutations? | Reverse the sample with a fixed mask and with a transported mask. | The proof uses shared position-free projections. |
| Does attention copy orthogonal inputs? | Two unit vectors, a common growing norm and unequal rates of growth. | The unequal-growth example qualifies the published erratum. |
| What does the printed particle denominator imply? | Checked the rendering of Chemnitz et al., p. 98. The literal reading yields uniform weights. The second output detects this, while the first does not. | The varying-index interpretation remains an [editorial conjecture](../config/errata.json). |
| What does the Euler experiment establish? | Compare successive endpoint estimates and the constant-token recurrence. | These are finite examples. No general convergence theorem is claimed. |
| Can a decoder recover the input from the final state? | Exhibit two messages with the same state and distinct cross-attention readouts. | This proves a collision for the chosen encoder. |
| Can two heads be combined? | Compare their effective coefficients across output coordinates, then perturb one value. | The argument fixes the attention maps and the value path. |
| Why can cached decoding work? | Induct over layers with unchanged prefix inputs, positions, weights and causal visibility. A bidirectional counterexample breaks prefix stability. | Deterministic inference with tokenwise residual, normalization and feed-forward operations. |

## Numerical checks

- [Attention](../tests/test_attention.py) compares outputs and gradients against PyTorch scaled dot-product attention with unequal sequence lengths. It checks both masked and unmasked cases and rejects empty attention rows.
- [Recurrence](../tests/test_recurrence.py) compares automatic differentiation with the unrolled formula for five transition coefficients. It also checks the contribution of an intermediate loss and separates gradients through scores and values.
- [Blocks](../tests/test_blocks.py) compares pre-norm and post-norm outputs and gradients with an independent implementation using PyTorch primitives. Tests include a constant row, different token and head counts, and a residual path with a singular Jacobian.
- [Decoding](../tests/test_decoding.py) compares nine combinations of chunk boundaries and key-value sharing with a full causal pass. The reference uses complex multiplication for the rotations. The [lab](../notebooks/04-decoding.ipynb) isolates a reset position and an incorrectly aligned mask.
- [Sources](../tests/test_sources.py) checks the inventory, locators, correction references, optional file pins and invalid input handling. Bounds checks cannot establish the meaning of a passage.

These CPU examples use double precision. They do not measure accelerator speed, deployment memory, long-context accuracy or training stability.

## Open work

Pages 64-65 now provide a delayed test with fresh dimensions, a masked gradient and a shifted maximum. Record a first attempt before the key. No learner outcomes have been collected. A full source audit and independent mathematical review remain open.

## Second edition

| Result | Evidence | Scope |
| --- | --- | --- |
| Softmax and covariance | pp. 9-12, Lab 01, [example tests](../tests/test_derivations.py) | Centered independent vectors for the trace formula. Finite scores on a fixed visible set for the Jacobian. |
| Euler error | pp. 13-14 and common-state closed form | Smooth identity-projection field at a fixed horizon. Existence uses the local ODE theorem. |
| Recurrent paths | pp. 24-29, Lab 02 | Matrix order, shear, reset counterexample and a two-unit rank reversal. |
| Deletion | pp. 39-41, Lab 03, [ablation tests](../tests/test_blocks.py) | Selective output lies in the shift direction. The zero Pre-LN uniform read depends on the input. |
| Cache | pp. 51-53, Lab 04 | Rate is inherited or checked. Cache identity, layer and input history remain caller responsibilities. The two-layer example omits normalization and MLPs. |
| Exact tiles | pp. 56-63, Lab 05, [tests](../tests/test_tiled.py) | Two-dimensional float32/64 head, fixed support, finite representable intermediates. First-order gradients only. Empty final rows raise. No GPU benchmark or claim about peak memory. |

The [source-first audit](../knowledge/coverage.csv) includes all 51 numbered exercises from Prince 12, Bishop 12 and Aggarwal 8 and 12. It also covers the 19 numbered figures and 20 numbered equations of Prince 12 plus five selected items. Run `python -m scripts.audit --gaps`. The validator can detect a missing member of a declared set or a stale destination. Editorial judgments still require comparing the passages in both directions. The inventory does not count unique concepts or measure total five-book coverage.

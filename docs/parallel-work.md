# Parallel production plan for Deep Learning Synthesis

The [routing handoff](../audits/routing.md) closes M5C and its hard-attention extension. See the [M5D review](../audits/structures.md). Finish the combined editions before M5E. The assignments below preserve the original M5B planning baseline.

This is a work plan. The [source inventory](../knowledge/coverage.csv), [review record](../audits/source-review.md) and current manuscript decide what is still open. At the M5B handoff, 230 cited passages had been reviewed across nine parts. Of 95 scoped objectives, 16 were complete, 50 extended, 10 consolidated and 19 deferred. The [89 source chapters](../knowledge/chapters.csv) still need individual inventories. The 19 items measure only the gaps in the counted sample.

## M5C • Conditional computation

Use this original fixture for all four parallel assignments. Change one assumption at a time.

- Keep stable token identities a, b, c, d. Their scalar rows in X have values 2, 4, 6, 9. Give each of two experts two slots. The router has two affine outputs with logits (7 − x, 0). The larger wins, with A first on ties. Softmax runs across experts.
- Use one hidden ReLU unit per expert, no expert biases, input weights 1 and output weights 1 and 2 for A and B. Add the selected update to the input. Start with unit gate weight. Compare probability weighting separately.
- Preserve input order within each queue. Admit first choices before offering rejected tokens the remaining second choices. An unserved token retains its residual. Compare unlimited capacity, dropping the update, then rerouting.
- Keep the four original IDs when trying order c, b, a, d. Undo the permutation before comparing outputs. Separate requested load, accepted load and unused slots. Test stable priorities as a repair. A permutation of independent batch rows is different from reordering a causal sequence.
- Count stored weights, active weights per token and distinct weights touched by the batch. Count router biases explicitly. Compare with one dense two-unit FFN under a stated budget. Count allocated slots separately from arithmetic. No timing claim follows.

### Run four assignments at once

| Owner | Own output | Required independent evidence |
| --- | --- | --- |
| Sources | Proposed passage rows and errata notes | Read related Prince and Bishop pages and versioned routing papers. Record edition, physical and printed pages, locator, assumption, check and destination. Separate Switch-style probability gates from the unit-gate example. |
| Mathematics | Derivation, reference loop and failure cases | Derive capacity, residuals and a load penalty. Explain what differentiates through top-1 selection. Construct a counterexample to permutation symmetry and state a sufficient repair. |
| Implementation | CPU module, Lab 10 and tests | Implement sparse gather, expert evaluation and scatter. Compare with a separately written dense reference and all 24 orders. Test ties, empty queues, overflow, masks and finite differences away from selection boundaries. |
| Figures | Original drawing code, caption and interaction prototype | Keep IDs fixed across panels. Draw empty slots and the bypass. Toggle policy and arrival order. Label the changed residual, test grayscale and a 390 px viewport. |

Each owner works in a separate draft directory outside the tracked manuscript. Return the base commit, artifacts, commands with measured results, assumptions and unresolved checks. No worker edits the common registry or publishes.

### Join, challenge and publish

1. The editor compares the independent outputs by token ID. With unit gates the unlimited answers are (4, 8, 12, 27). Dropping gives (4, 8, 6, 27) and rerouting gives (4, 8, 18, 27). Reversing a and c changes which residual stands alone. The router stores four parameters and both experts together store four. A served token uses six and a dropped token uses four. Resolve disagreements before drafting.
2. One author writes the full lesson, questions, separate solutions, recall, margin checks and transfer. Ask whether sorting by confidence lets a later token alter an earlier prediction. Revisit the decoder's causal test. Check the answer against a prefix-only dispatch rule.
3. The integrator alone registers tags, figures, notebooks and references, edits shared files and builds all editions. A fresh reviewer solves the exercise blind, checks every changed locator, diagram and link and returns reproducible defects. Repair and rerun affected checks before release.
4. Follow [the review procedure](../knowledge/README.md) and [build instructions](../README.md). Never approve a digest to silence a failure. Report missing original pages explicitly. Publish one verified change to main, verify its remote tree and record the next lesson. Keep private reading copies and local settings outside Git.

## Remaining work in dependency order

Each row can use the same four assignments, followed by one author and an independent reviewer. Prepare source inventories for later rows concurrently. Freeze the example and notation before parallel implementation. Release one coherent lesson at a time.

| Order | Independent preparation | Integration requirement |
| --- | --- | --- |
| M5D • Vision, graphs and modalities | Patch and shifted-window drawings, graph relabeling proof, rectangular cross-modal reference. Read Prince 13, Bishop 13 and Aggarwal 10 for graphs. | Use the same records under three masks. Transform features and masks together, then fix one incorrectly. Verify dimensions, disconnected rows, boundary pixels and a changed modality. |
| M5E • Dynamics and reliability | Derive the residual step and particle interactions, simulate refinement, check the hypotheses of graph certificates in the Bülte volume, chapters 3 and 15. | Quantify one finite-step error, break an assumption and name the threat model. Preserve the distinction between the printed equation 3.50 and the proposed reading. |
| Volume II closure | Inventory the remaining recurrent and application cases. Compare each objective with its actual destination. | Debug a decoder and transfer to a new mask, graph or modality with changed dimensions. Record outstanding work by destination. |
| M6 • Volume I, 39 source chapters | Linear maps and differentials, probability and information, regression and kernels, optimization and networks, convolution and symmetry. Bring forward a prerequisite if it blocks Volume II. | Train a tiny classifier, independently check its gradient, break shift symmetry at a boundary and justify the attention scaling assumption. |
| M6 • Volume III, 20 | Structured inference and samplers, latent variables and variational methods, adversarial models, flows and diffusion, decisions and control. | Compare two samplers on one known target, derive an evidence bound with the errata and separate a density from a policy. |
| M6 • Volume IV, 21 | Approximation and generalization, optimization dynamics, scientific ML, robustness, interpretation and ethics. | Reconstruct a theorem, violate one hypothesis and identify a decision its guarantee cannot settle. |
| Final assembly | Audit appendices, exercise sets, figures, unnumbered examples, errata and cross-volume dependencies. | Account for all 89 chapter assignments including the nine in Volume II. Check return links, search, indexes, lab reproducibility and every edition. Publish a scope statement and distinguish learner evidence from tests. |

## Original assignments for the 19 deferred objectives

These are proposed homes. Keep each row deferred until the exact original objective and its worked destination have been compared.

| Source | Items | Owner and test |
| --- | --- | --- |
| Aggarwal 8 | Exercises 1, 2, 3, 5, 6, 8 | Sequence applications. Compare time splits, grouped state, recommendation, anomalies, labeling and online updates without temporal leakage. |
| Aggarwal 8 | Exercises 10, 12 | M5D. Test multilingual alignment and a two-dimensional recurrence against changed masks. |
| Aggarwal 12 | Exercise 1 | Resolved in [Routing 07–08](../volumes/02-transformers/routing.tex) and Lab 10. Compare exact gradients and the sampled estimator. |
| Aggarwal 12 | Exercises 3, 4 | Volume I. Compare competitive learning and two lattice geometries. |
| Aggarwal 12 | Exercises 5, 6 | Volume III. Solve a saddle problem and check alternating updates. |
| Aggarwal 12 | Exercises 8, 9, 12 | M5D. Derive the affine sampling grid and compare spatial and channel attention. |
| Prince 12 | Figures 16, 17, 18 | M5D. Trace image causality, patch embedding and shifted windows. Revisit generation in Volume III. |

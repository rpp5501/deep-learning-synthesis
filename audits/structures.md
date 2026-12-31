# Four slips in three arrangements · 2026-12-30

[Vision](../docs/vision.md) · [Graphs](../docs/graphs.md) · [Multimodal transformers](../docs/multimodal.md)

The lesson, exercise and recall sources share four positive readings. The three reading copies include the five original diagrams, separate answers and fourteen cover-and-recall prompts. The private book files matched the five source copies and correction sheet by checksum. See the [edition manifest](../config/sources.json). All example numbers, masks, diagrams and interventions here are original.

## Vision

[Fourteen passages](../knowledge/vision.csv). I checked Prince pp. 230–232 in print against PDF pp. 244–246. Figure 12.16 motivates the raster factorization. Figures 12.17–18 distinguish patch embedding and multiscale windows. The contrast projection, class-key intervention and clipping experiment are simplified constructions. [Liu et al., Swin Transformer, 2103.14030v1, p. 5, Figure 4](https://arxiv.org/pdf/2103.14030v1#page=5) supplies the cyclic packing and boundary mask. The mean-only demonstration omits learned bias, nonlinear blocks and merging.

Aggarwal pp. 338–339, 440–442 and 485 distinguish the channel gate and spatial sampler. I used centered column coordinates for rotations, uncentered pixel coordinates for translation and an explicit output bias in the gate. Changing output-to-source sign or padding changes the answer. The printed exercises supply objectives, not these numerical solutions. The recurrence at p. 304 is an open design question. Two parents restrict its past.

## Graphs

[Eleven passages](../knowledge/graphs.csv). Prince pp. 246, 250 and 260, Bishop and Bishop pp. 412, 415–418 and 421, Aggarwal pp. 366 and 369. The features are rows. When a book places one node in each column, transposition puts the feature map on the right and the transposed aggregation on the left. The example uses undirected edges. Row normalization still distinguishes sender and receiver.

I checked the [Bishop corrections dated July 12, 2025, p. 5](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=5). The weight collection on p. 418 is a set of weights. The example does not rely on the neighboring p. 419 formula. The fixed-vector proof and sender ranking test apply to the specific normalizations and scalar additive scores given. A general edge network need not preserve rank.

## Multimodal transformers

[Eight passages](../knowledge/multimodal.csv). Prince p. 227 and Aggarwal p. 440 motivate the two streams and caption context. The example contrasts a word-by-patch matrix with the image-by-caption matrix in [Radford et al., Learning Transferable Visual Models From Natural Language Supervision, 2103.00020v1, p. 5, Figure 3](https://arxiv.org/pdf/2103.00020v1#page=5). The positive logit scale is fixed for arithmetic. Changing a value alone is deliberately different from moving a complete patch. The paired-code construction for Aggarwal p. 304 covers two known meanings. It does not establish performance on unseen meanings.

## Coverage and release

Eight deferred entries have worked treatments. The integrated manuscript marks these eight entries extended. Ten of the original 95 items remain deferred. The previous PDFs still describe the earlier scope.

| Inventory | Destination | Discriminating check |
| --- | --- | --- |
| Prince 12, Figure 16 | VISION/04 | Shifted targets versus residual leakage |
| Prince 12, Figure 17 | VISION/01 | Two distinct patches with one embedding |
| Prince 12, Figure 18 | VISION/03 | A corner impulse separates clipping from wrapping |
| Aggarwal 8, Exercise 12 | VISION/04 | Two paths from the upper left and none from the upper right to lower left |
| Aggarwal 12, Exercise 8 | VISION/05 | Equal orthogonal columns and positive determinant |
| Aggarwal 12, Exercise 9 | VISION/05 | A blank row becomes nonzero under replication |
| Aggarwal 12, Exercise 12 | VISION/06 | Recompute the gate after moving the grid |
| Aggarwal 8, Exercise 10 | MULTIMODAL/04 | Reverse an unpaired dictionary without changing reconstruction |

Independent arithmetic checks cover the two graph wiring errors, the window partitions, the two-direction loss and the changes in visual evidence. The first local proof caught a long title and a math command that needed braces. Both were revised. The local machine disconnected before a complete book build. [Main run 18](https://github.com/rpp5501/deep-learning-synthesis/actions/runs/52895942117) passed 290 tests, including the isolated layout check for all 23 pages, and all thirteen notebooks. The public builds and link checks in that run used the 141-page edition and its 14 recall pages. No learner trial or speed measurement has been made.

## Combined edition in progress

This draft registers the chapters, charts, prompts, page definitions, paper versions, reference index, exercises and shared recall. A separate check of the masters found 164 book pages and 17 recall pages, matching prompts in reading order, with 59 extended items and 10 deferred. The nine combinations of word and record controls gave the predicted values. The source review covers the content. It cannot establish layout or link quality.

Next, run the rendered-source check, both builds, the full CPU suite and navigation checks on this tree. Inspect the new pages, grayscale figures and narrow interactive view. The two checked-in PDF snapshots still end at Chapter 7. The snapshot test should flag that difference until the combined release is reviewed. Replace only reviewed public files, rebuild private copies separately and verify the workflow before starting M5E.

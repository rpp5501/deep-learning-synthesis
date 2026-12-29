# Position and stability · M5A

Reviewed 28 December 2026 against the M4 decoder. [Read the lesson](../volumes/02-transformers/stability.tex) on pp. 92–101, attempt [the voyage](../exercises/stability.tex) on p. 102 before its solution on p. 103, then run [Lab 08](../notebooks/08-stability.ipynb). The delayed assessment moves to pp. 104–105. The [new recall sheets](../volumes/02-transformers/stability-recall.tex) are pp. 115–116 of the book and 10–11 of the review.

## What the examples establish

- Moving both words one seat takes the two additive scores from (2, 2) to (0, 0). Only the next move changes the odds. With fixed support and finite scores, subtracting a common reference score gives all the log odds. This is why we can check equality of two softmax rows without forming either denominator.
- A common change of origin preserves rotary gaps. Dividing the angles by two changes the gaps. The one-frequency figure shows a collision at four steps and the price of avoiding it at two. Different frequencies need not collide together.
- A common feature shift passes through the residual stream in Pre-LN. A final LayerNorm can erase it. Moving the normalization changes which branch sees the shift. The argument concerns a specific perturbation, not convergence.
- In the four-record calibration fit, fixed targets and identical normalized inputs give identical deterministic updates. With one record doubled, batch normalization changes even the other records. The lab fits only the gains and offsets, starting from one and zero. It uses 256 full-batch gradient steps at rate 0.5, population moments and zero stabilizer for the exact symmetry. A positive stabilizer supplies a counterexample. Least squares and autograd provide separate checks.
- A bounded cosine score gives a sharp cap on the largest weight in a finite row without biases. The spherical second moment needs an independent uniform direction given the query. The union bound needs no independence among keys. Copying the query breaks the first condition.
- At a zero SiLU gate the signal derivative vanishes while the gate derivative can survive. At width eight a 16-unit ordinary branch uses 256 weights. Gated widths ten and eleven straddle this count. The copied gate in the decoder experiment controls the initial values, not the budget.

## CPU evidence

PyTorch 2.9.1+cpu, float64, seed 0. The control uses the two M4 blocks with width 8, two heads and hidden width 16. Lab 08 checks agreement with the original forward pass at absolute tolerance 1e-10. On the untrained model and “go go home”, restore the control before each change.

| Change | Maximum absolute logit difference |
| --- | ---: |
| Move both branch norms after addition, retain final norm | 0.171896 |
| Replace LayerNorm with RMSNorm | 0.691607 |
| Use cosine scores at scale two | 0.043049 |
| Copy each up projection into a SiLU gate | 0.223239 |

These are sensitivities at initialization. When changing only the origin by two within each position scheme, the maximum difference is 0.568915 for additive sinusoids, 2.78e-16 for rotary and zero for a linear distance penalty. These tests use the full sequence. They do not implement new cache modes.

Train a fresh rotary decoder on the three M4 messages with Adam at 0.03 for 120 full-batch steps. Freeze the model. Score identical prefixes including STOP and excluding padding. The training query positions are 0, 1 and 2.

| Quantity | Original rates | Half rates |
| --- | ---: | ---: |
| Probability of home after “go go” | 0.000505 | 0.192099 |
| Mean loss on “go go home” | 2.173038 | 0.645878 |
| Mean loss on “go go” | 0.366972 | 0.421402 |
| Mean loss on eight copies of go followed by home | 5.629539 | 5.394052 |
| Sum at positions 0–2 on that same sequence | 9.592522 | 3.343319 |
| Mean at positions 3–9 on that same sequence | 6.671838 | 7.228172 |

Loss is in nats, per target for means. Subtract the first three losses from ten times the overall mean and divide by seven. The gain at familiar positions more than pays for the deterioration at new ones. One synthetic sequence cannot establish long-range generalization. A stronger test would vary the distance to an indispensable clue while matching local context and scoring the dependent token.

## Source review

The [30 passage records](../knowledge/stability.csv) separate original interventions from the textbook arguments and [versioned papers](../knowledge/papers.csv). The position grid adapts Prince's visual progression and translates the axes and pair order against Bishop & Bishop. The retraining problem makes Aggarwal's change of data explicit. The right-angle argument separates symmetry from independence and adds the many-key case. Checked the relevant Drive text and captions and consulted the registered Bishop correction sheet. On 29 December the [rendered comparison](late-review.md) identified and corrected three physical page numbers in the Aggarwal records. The original review below predates M5B. In the 130-page edition the delayed assessment is on pp. 116–117 and the stability recall on pp. 127–128. No source files or private annotations are included.

[Coverage](../knowledge/coverage.csv) now records 16 complete, 45 extended, 10 consolidated, 2 partial and 22 deferred objectives among 95. Prince Fig. 12.5 and Aggarwal Ch. 8 Ex. 9 moved from partial to extended. Bishop Ch. 12 Ex. 8 moved from deferred to extended. The RBF connection and boundary treatment of shifts remain partial. The passage index now has 200 rows. These counts describe the tracked objectives only.

## Local verification

- All 185 tests passed. Ran the eight CPU notebooks in order, the coverage audit with gaps, both portable PDF builds, both Pandoc builds, the navigation checker and the compact PDF and interactive HTML builds.
- The 116-page book retains the prior text on pp. 1–91 and a pixel-identical introduction at default resolution. Inspected new pages in grayscale and checked the 11-page review. A recall heading that crowded its link was shortened. Simulated private source link placement without copying or distributing private PDFs.
- The two Pandoc editions passed 405 and 88 link checks. The 98-page compact PDF has 116 bookmarks. The compact build checked 581 PDF links and 880 HTML links. Inspected the new diagrams, recall jumps, question and solution links, all 66 disclosure prompts and seven slider settings at a 390 px viewport in Edge.
- These checks establish local behavior. Native TeX, remote CI, live publisher availability, independent mathematical review and learner outcomes are outside this evidence.

## Next · M5B

Start with the two M4 heads. Tie only their key and value projections and compare a one-group cache with an explicitly repeated reference for every prefix and packet split. Verify that separate queries can give different reads from shared keys and values. Count actual cached elements and bytes before making any timing claim. Generalize to intermediate group counts with a divisible head count. Then compare latent compression, exact tiles, sparse masks and kernel approximations under matched dimensions, separating changes of storage from changes of operator. Return to Aggarwal Ch. 12 Ex. 10 when deriving the RBF connection.

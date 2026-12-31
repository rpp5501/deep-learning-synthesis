# Find the source passage

Choose a lesson, then follow a source link. Numbers beside authors are printed pages. The PDF column counts from the first page of the cited edition. Some publishers require access or open at the chapter. Use the locator to find the passage. [Editions](../config/sources.json) · [Papers](../knowledge/papers.csv)

## Attention 01

**2 · What does one token read?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 443](https://doi.org/10.1007/978-3-031-29642-0_12) | 457 | Section 12.2.4 / Fig. 12.5 | **Reading source records** · Compare the encoder states accessible to the two decoders |
| [Prince 211](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=225) | 225 | Section 12.2 / Fig. 12.3 | **Query key value distinction** · Recover the first output by hand |

## Attention 02

**3 · Build the whole head**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 403](https://doi.org/10.1007/978-3-031-45468-4_12) | 419 | Exercise 12.1 (continues on 404 / PDF 420) | **Maximum weight** · Maximize a squared coordinate on the unit sphere and check when equality is attainable |
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Section 12.1.5 / Eq. 12.14 | **Scaled scores** · Match PyTorch forward pass and gradients |

## Attention 03

**4 · Two ways to store tokens**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 208](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=222) | 222 | Eq. 12.2 | **Affine values** · Derive the common shift in every read from unit row sums |
| [Prince 210](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=224) | 224 | Eq. 12.4 | **Affine scores** · Test shared key shifts and the perpendicular query condition |
| [Prince 212](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=226) | 226 | Eq. 12.6 and Fig. 12.4 | **Column broadcasts** · Transpose the bias broadcasts and trace a three-by-two column softmax through the value product |
| [Prince 214](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=228) | 228 | Section 12.3.2 / Eq. 12.9 | **Column tokens** · Transpose all three affine projections and test a rectangular mask |
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Section 12.1.5 / Eq. 12.14 | **Row convention** · Track the key axis and compare score gaps under shared shifts |

## Attention 04

**7 · Why a square root?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.4 | **Variance of the score** · Identify which independence hypotheses delete the cross terms |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.4 | **Softmax sensitivity** · Check derivative for two keys and a shared shift |
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Section 12.1.5 | **Scaling factor** · Check why the denominator depends on the key width |
| [Prince 214](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=228) | 228 | Section 12.3.2 | **Scaled scores** · Compare the scale in column notation |

## Attention 05

**8 · When order matters**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Berlyand & Jabin 130](https://doi.org/10.1515/9783112218211-011) | 139 | Definitions 11.6.1 and 11.6.2 through equation 11.45 | **Translations versus permutations** · Compare adjacent sums with and without the pair across the boundary |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.3 | **Permutation equivariance** · Compare fixed and transported causal masks |

## Attention 06

**9 · Does orthogonality imply copying?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.3 | **Orthogonal inputs** · Compare equal norms with exponential growth |
| [Errata 5](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=5) | 5 | Correction to exercise 12.3 | **Limit qualification** · Separate convergence of weights and outputs |
| [Bishop 362](https://doi.org/10.1007/978-3-031-45468-4_12) | 378 | Section 12.1.2 / Eq. 12.2 | **Value mixture** · Separate convergence of weights from convergence of the vectors |
| [Bishop 363](https://doi.org/10.1007/978-3-031-45468-4_12) | 379 | Section 12.1.3 / Eq. 12.5 | **Normalized scores** · Inspect the weight on the other orthogonal input |

## Attention 07

**10 · A readout becomes a velocity**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Chemnitz et al. 98](https://doi.org/10.1007/978-3-032-19919-5_3) | 111 | Section 3.4.3 / Eq. 3.50 | **Continuous depth** · Use unequal scores to expose a constant denominator |

## Attention 08

**11 · Which directions carry variance?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.4 | **Independent anisotropic projections** · Compare trace predictions before and after reversing key axes |

## Attention 09

**12 · All the slopes of one row**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.4 | **Full Jacobian and rounding** · Recover the winning diagonal from four off-diagonal entries |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Section 12.10 exercise 11 | **Temperature and ties** · Contrast a unique maximum with a tie and predict the log-temperature gradient for both value columns |

## Attention 10

**14 · Two independent permutations**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.3 | **Independent source and query shuffles** · Move the two mask axes independently |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.7 | **Combining equivariant heads** · Commute row permutations through concatenation |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Section 12.10 exercise 13 | **Set aggregation** · Distinguish per-item outputs from invariant pooling |

## Attention 11

**15 · Do the particles stay finite?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Chemnitz et al. 69](https://doi.org/10.1007/978-3-032-19919-5_3) | 82 | Section 3.2.2 / Eq. 3.6 | **Neural ODE discretization** · Bound the discrete and continuous paths on one ball |
| [Chemnitz et al. 98](https://doi.org/10.1007/978-3-032-19919-5_3) | 111 | Section 3.4.3 / Eq. 3.50 | **Identity read velocity** · Separate uniform drift from relaxation |

## Recurrence 01

**19 · What survives the last step?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 268](https://doi.org/10.1007/978-3-031-29642-0_8) | 284 | Section 8.2 / Fig. 8.2 | **Shared transition** · Unroll the loop without introducing new trainable weights |
| [Bishop 380](https://doi.org/10.1007/978-3-031-45468-4_12) | 396 | Section 12.2.5 / Fig. 12.13 | **State passed along a sequence** · Check the three-step state against the weighted sum |

## Recurrence 02

**20 · Count every use of a weight**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 273](https://doi.org/10.1007/978-3-031-29642-0_8) | 289 | Section 8.2.2 Eq. 8.3 | **Loss terms at several steps** · Add the local residual in exercise 2 with squared losses |
| [Aggarwal 274](https://doi.org/10.1007/978-3-031-29642-0_8) | 290 | Section 8.2.2 step iii | **Shared weight gradient** · Compare the sum over uses with a finite difference |
| [Aggarwal 274](https://doi.org/10.1007/978-3-031-29642-0_8) | 290 | Section 8.2.2 / Truncated Backpropagation Through Time | **Truncated BPTT** · Detach the second state and compare forward value and slope |
| [Aggarwal 279](https://doi.org/10.1007/978-3-031-29642-0_8) | 295 | Section 8.3 / Eq. 8.6 | **Products of local derivatives** · Compare one half with two for the linear update |

## Recurrence 03

**21 · Can the receiver choose to keep?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 286](https://doi.org/10.1007/978-3-031-29642-0_8) | 302 | Section 8.5 gate and cell displays | **LSTM gates and cell update** · Distinguish the proposed increment from the stored state |
| [Aggarwal 287](https://doi.org/10.1007/978-3-031-29642-0_8) | 303 | Section 8.5 / Eq. 8.9 | **Direct cell derivative** · Include the indirect candidate path in exercise 3 |
| [Aggarwal 288](https://doi.org/10.1007/978-3-031-29642-0_8) | 304 | Section 8.6 display before Eq. 8.10 | **GRU reset and update gates** · Reset the candidate input while keeping the old-state path |

## Recurrence 04

**22 · A decoder with one clue**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 381](https://doi.org/10.1007/978-3-031-45468-4_12) | 397 | Section 12.2.5 / Fig. 12.14 | **Autoregressive decoding** · Follow the start symbol through the first prediction |
| [Bishop 382](https://doi.org/10.1007/978-3-031-45468-4_12) | 398 | Section 12.2.6 bottleneck discussion | **Single summary** · Compare common prefixes after equal final states |
| [Aggarwal 293](https://doi.org/10.1007/978-3-031-29642-0_8) | 309 | Section 8.7.3 / Fig. 8.10 and following paragraph | **Training and generation inputs** · Identify where the previous symbol originates |

## Recurrence 05

**23 · Add the question to the key**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 443](https://doi.org/10.1007/978-3-031-29642-0_12) | 457 | Section 12.2.4 / Fig. 12.5 | **Source states as records** · Expose all three records to the first query |
| [Aggarwal 444](https://doi.org/10.1007/978-3-031-29642-0_12) | 458 | Section 12.2.4 / Eqs. 12.4-12.5 | **Combine state and context** · Separate the weighted sum from the output classifier |
| [Aggarwal 445](https://doi.org/10.1007/978-3-031-29642-0_12) | 459 | Section 12.2.4 / Eqs. 12.6-12.7 and final paragraph | **Additive scoring and timing** · Remove the nonlinearity and check cancellation at fixed support |

## Recurrence 06

**24 · Two questions, three records**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Section 12.1.5 / Eq. 12.14 | **Scaled dot products** · Compare two by three probabilities against the CPU implementation |
| [Bishop 390](https://doi.org/10.1007/978-3-031-45468-4_12) | 406 | Section 12.3.4 | **Source of projections** · Separate target queries from source keys and values |
| [Prince 226](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=240) | 240 | Section 12.8 / Fig. 12.13 | **Target mask** · Keep all valid source positions visible at the first step |
| [Prince 227](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=241) | 241 | Section 12.8 / Fig. 12.14 | **Encoder and decoder projections** · Transpose the token convention and retain two output tokens |

## Recurrence 07

**25 · Which quantity did you change?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 444](https://doi.org/10.1007/978-3-031-29642-0_12) | 458 | Section 12.2.4 / Eq. 12.4 | **Value path** · Distinguish an input perturbation from a value perturbation |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.4 | **Score path** · Check a shared shift and the derivative of a simultaneous perturbation |

## Recurrence 08

**26 · Which way do the arrows run?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Berlyand & Jabin 144](https://doi.org/10.1515/9783112218211-012) | 153 | Appendix A / Eq. A.8 | **Matrix chain rule** · Reverse the order of two distinct state transitions |
| [Aggarwal 274](https://doi.org/10.1007/978-3-031-29642-0_8) | 290 | Section 8.2.2 step iii | **Shared gradients** · Sum outer products across steps |
| [Aggarwal 279](https://doi.org/10.1007/978-3-031-29642-0_8) | 295 | Eq. 8.6 | **Jacobian products** · Separate a norm bound from the realized gradient |
| [Aggarwal 304](https://doi.org/10.1007/978-3-031-29642-0_8) | 320 | Section 8.10 exercise 4 | **State dependent gain** · Compare zero and saturated preactivations |

## Recurrence 09

**28 · Where does a gate act?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 286](https://doi.org/10.1007/978-3-031-29642-0_8) | 302 | Section 8.5 | **LSTM gate bundle** · Count weights and biases for two units |
| [Aggarwal 287](https://doi.org/10.1007/978-3-031-29642-0_8) | 303 | Eq. 8.9 | **Direct derivative** · Hold the previous hidden state fixed |
| [Aggarwal 288](https://doi.org/10.1007/978-3-031-29642-0_8) | 304 | Section 8.6 before Eq. 8.10 | **Reset convention** · Test the commutator with a swap |

## Recurrence 10

**30 · Which path carries the change?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 444](https://doi.org/10.1007/978-3-031-29642-0_12) | 458 | Eq. 12.4 | **Read paths** · Separate score and value perturbations |
| [Aggarwal 445](https://doi.org/10.1007/978-3-031-29642-0_12) | 459 | Eqs. 12.6-7 | **Ranking with two features** · Reverse the preference with two shifted tanh features |

## Blocks 01

**34 · Two ways to get four**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 214](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=228) | 228 | Section 12.3.3 / Eqs. 12.10-11 | **Independent attention maps** · Compare the first two queries under uniform and selective reads |
| [Bishop 367](https://doi.org/10.1007/978-3-031-45468-4_12) | 383 | Section 12.1.5-12.1.6 / Algorithm 12.1 value comment and Eq. 12.18 | **Projected value width** · Multiply X by the value matrix with d_v unequal to D |
| [Errata 4](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=4) | 4 | Page 367 Algorithm 12.1 line 3 | **Output notation** · Delete the output list and distinguish this from the width comment |

## Blocks 02

**35 · Where the heads meet**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 367](https://doi.org/10.1007/978-3-031-45468-4_12) | 383 | Section 12.1.6 / Eq. 12.19 | **Concatenation and projection** · Verify the sum and difference coordinates |
| [Bishop 368](https://doi.org/10.1007/978-3-031-45468-4_12) | 384 | Section 12.1.6 / Fig. 12.7 and Algorithm 12.2 | **Token and head counts** · Use three tokens and only two heads |
| [Errata 4](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=4) | 4 | Page 368 both corrections to Algorithm 12.2 | **Head index** · End the output list at token N and the concatenation at head H |
| [Prince 215](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=229) | 229 | Section 12.3.3 / Fig. 12.6 and Eq. 12.12 | **Column convention** · Transpose the output projection and stack heads vertically |
| [Aggarwal 451](https://doi.org/10.1007/978-3-031-29642-0_12) | 465 | Section 12.2.5.5 first paragraph | **Unequal widths** · Restore width eight from three heads of width two |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Section 12.1.7 / Last paragraph | **Input span** · Map identical input rows onto a perpendicular direction |
| [Errata 4](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=4) | 4 | Page 369 last paragraph | **Span claim** · Distinguish projected values from raw input vectors |

## Blocks 03

**36 · Can two heads become one?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 368](https://doi.org/10.1007/978-3-031-45468-4_12) | 384 | Paragraph before section 12.1.7 | **Value and output products** · Rescale a value projection and inversely rescale its output block |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.5 equations 12.42-43 | **Rank limit** · Check the weight matrix shape before comparing two scalar heads with a rank-one product |
| [Aggarwal 451](https://doi.org/10.1007/978-3-031-29642-0_12) | 465 | Section 12.2.5.5 paragraph citing reference 335 | **Head pruning** · Separate exact deletion from validation loss after ablation |

## Blocks 04

**37 · What does a token keep?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 216](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=230) | 230 | Fig. 12.7 and section 12.4 | **Feature normalization** · Shift one token and test other rows independently |
| [Bishop 229](https://doi.org/10.1007/978-3-031-45468-4_7) | 246 | Section 7.4.3 / Eqs. 7.58-60 | **Token mean** · Use the row mean mu_n in Eq. 7.59 and check constant rows with positive epsilon |

## Blocks 05

**38 · One network at every token**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Section 12.1.7 / Fig. 12.9 and Eq. 12.22 | **Shared network** · Change only the last input of the feed-forward network |
| [Bishop 371](https://doi.org/10.1007/978-3-031-45468-4_12) | 387 | Section 12.1.7 / Algorithm 12.3 | **Post-LN order** · Follow both residual additions on the first token |
| [Prince 216](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=230) | 230 | Section 12.4 / Eq. 12.13 | **Post-LN columns** · Check the shared network sees a single embedding |

## Blocks 06

**39 · Move the normalization**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Section 12.1.7 / Eqs. 12.20-21 | **Attention order** · Recompute both heads using the normalized input |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Section 12.1.7 / Eqs. 12.22-23 | **Feed-forward order** · Check whether the hidden unit activates in each order |

## Blocks 07

**40 · What can a skip path guarantee?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Section 12.1.7 / Eq. 12.21 | **Shift symmetry** · Add a separate constant to one row and compare before and after a final normalization |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Section 12.1.7 / Eq. 12.23 | **Jacobian cancellation** · Test a centered direction at zero under a negative half identity branch |

## Blocks 08

**41 · Which head can the block see?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 368](https://doi.org/10.1007/978-3-031-45468-4_12) | 384 | Algorithm 12.2 with correction | **Projected head deletion** · Decide whether the projected contribution is a constant row |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Eqs. 12.20-21 | **Post-normalization visibility** · Ablate each head at a named point |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Eqs. 12.22-23 | **Pre-normalization visibility** · Change the second input and repeat both ablations |

## Blocks 09

**43 · Three ways a row can move**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 229](https://doi.org/10.1007/978-3-031-45468-4_7) | 246 | Eqs. 7.58-60 with token mean | **Layer norm Jacobian** · Check three distinct eigendirections |

## Blocks 10

**44 · Can coordinates be identified?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problems 12.1 and 12.5 | **Parameter count** · Count scores separately from learned weights |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercises 12.5 and 12.6 | **Factorization and freezing** · Distinguish a frozen map from input-dependent attention |

## Blocks 11

**45 · Can one token expose a tied key?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 214](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=228) | 228 | Section 12.3.3 / Eq. 12.10 | **Independent projections** · Swap query columns and double one key coordinate |
| [Prince 215](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=229) | 229 | Fig. 12.6 and Eq. 12.12 | **Joining the heads** · Transpose the joined reads and the output projection |
| [Prince 216](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=230) | 230 | Fig. 12.7 and Eq. 12.13 | **Residual paths** · Follow both additions at width two |
| [Bishop 371](https://doi.org/10.1007/978-3-031-45468-4_12) | 387 | Algorithm 12.3 | **Two Post-LN branches** · Rebuild the normalized first token |

## Blocks 12

**46 · What does sharing actually save?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 210](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=224) | 224 | Fig. 12.2 | **Value projection and mixing** · Separate the repeated diagonal value matrix from the scalar times identity in each mixing block |
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Eq. 12.14 | **Scaled self-attention** · Compare the concatenated map with a direct value product |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.6 | **Frozen row blocks** · Trace each zero block and double the input with frozen and recomputed weights |
| [Bishop 406](https://doi.org/10.1007/978-3-031-45468-4_12) | 422 | Exercise 12.16 | **Encoder parameter sharing** · Scale from 49 parameters to 24 independent layers and state which prediction arrays are included |
| [Devlin et al. 3](https://arxiv.org/pdf/1810.04805v2#page=3) | 3 | Section 3 and footnote 3 | **BERT-Large** · Explain why sixteen projections of width 64 span one 1024-wide matrix |
| [Devlin et al. 4](https://arxiv.org/pdf/1810.04805v2#page=4) | 4 | Sections 3 and 3.1 | **BERT input and objectives** · Separate the encoder from the pooler and tied prediction heads in Lab 03 |

## Position 01

**51 · How a token knows its place**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 213](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=227) | 227 | Section 12.3.1 / Fig. 12.5 (relative encoding continues on p. 214 / PDF 228) | **Absolute and relative features** · Compare positions of repeated tokens |
| [Bishop 374](https://doi.org/10.1007/978-3-031-45468-4_12) | 390 | Section 12.1.9 / Discussion of Eq. 12.25 | **Position as a linear shift** · Apply the angle sum rule |
| [Vaswani et al. 6](https://arxiv.org/pdf/1706.03762v7#page=6) | 6 | Section 3.5 | **Sinusoidal code** · Separate extrapolation of a function from quality at long lengths |

## Position 02

**52 · Rotate the question and the key**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [RoFormer 5](https://arxiv.org/pdf/2104.09864v5#page=5) | 5 | Eqs. 14-16 | **Rotary identity** · Shift both positions and test an oscillatory example |

## Position 03

**53 · One head, now in order**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 384](https://doi.org/10.1007/978-3-031-45468-4_12) | 400 | Section 12.3.1 / Decoder masking discussion | **Causal mask** · Compare the first causal output with and without rotation |
| [RoFormer 5](https://arxiv.org/pdf/2104.09864v5#page=5) | 5 | Eq. 16 | **Hand calculation** · Check quarter turns and three scalar reads |

## Decoding 01

**54 · Which work can we keep?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental attention | **Reuse after append** · Compare a cached step with a full forward pass |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.7 | **Incremental masked attention** · Identify one new query at each depth |

## Decoding 02

**55 · A mask with a moving origin**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental attention | **Rectangular visibility** · Append two records after a prefix of length two |
| [Bishop 384](https://doi.org/10.1007/978-3-031-45468-4_12) | 400 | Section 12.3.1 | **Visibility after a prefix** · Write the allowed key indices after two cached tokens |

## Decoding 03

**56 · What fits in the cache?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [GQA 2](https://arxiv.org/pdf/2305.13245v3#page=2) | 2 | Figure 2 | **Shared keys and values** · Count stored groups separately from query heads |
| [Shazeer 5](https://arxiv.org/pdf/1911.02150v1#page=5) | 5 | Section 3 | **Multi-query limit** · Calculate the byte count for one group |

## Decoding 04

**57 · One clock per feature pair**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [RoFormer 4](https://arxiv.org/pdf/2104.09864v5#page=4) | 4 | Section 3.2.1 | **Complex representation** · Convert one rotated inner product to a real part |
| [RoFormer 5](https://arxiv.org/pdf/2104.09864v5#page=5) | 5 | Section 3.2.2 | **Frequency schedule** · Compare the periods of two pairs |
| [Bishop 405](https://doi.org/10.1007/978-3-031-45468-4_12) | 421 | Exercises 12.9-10 | **Positional shifts** · Test the zero sine vector |

## Decoding 05

**58 · Read a mask as a derivative**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental self-attention | **Visibility derivative** · Track a loss through a rectangular mask |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.7 | **Two-layer state** · Check the updated input at the second layer |

## Decoding 06

**59 · How often do the bytes move?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental attention | **Append costs** · Sum the destination lengths of concatenations |
| [Shazeer 5](https://arxiv.org/pdf/1911.02150v1#page=5) | 5 | Section 3 | **Sharing and data movement** · Separate payload from measured traffic |

## Tiles 01

**62 · A row too long to keep**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Online 2](https://arxiv.org/pdf/1805.02867v2#page=2) | 2 | Algorithm 2 | **Safe exponentiation** · Add 1000 to every score |
| [Dao et al. 5](https://arxiv.org/pdf/2205.14135v2#page=5) | 5 | Algorithm 1 | **Weighted sum** · Split a row after the first key |

## Tiles 02

**63 · Change the ruler, keep the read**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Online 3](https://arxiv.org/pdf/1805.02867v2#page=3) | 3 | Algorithm 3 and Theorem 1 | **Online normalizer** · Halve the previous mass and numerator |

## Tiles 03

**64 · Can two workers merge answers?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Online 4](https://arxiv.org/pdf/1805.02867v2#page=4) | 4 | Equations 3-4 | **Associative reduction** · Merge disjoint summaries in two orders |
| [Dao et al. 5](https://arxiv.org/pdf/2205.14135v2#page=5) | 5 | Algorithm 1 | **Masked tiles** · Delay the first visible key |

## Tiles 04

**65 · Which arrays have to exist?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Dao et al. 5](https://arxiv.org/pdf/2205.14135v2#page=5) | 5 | Algorithm 1 and Theorem 1 | **Work and workspace** · Count tile elements and retained statistics |
| [Dao et al. 6](https://arxiv.org/pdf/2205.14135v2#page=6) | 6 | Section 3.2 | **Memory movement** · Distinguish capacity from traffic |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Section 12.10 exercise 2 | **Cost of attention** · Count all rectangular pair products |

## Tiles 05

**66 · Rebuild a probability on demand**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Dao et al. 20](https://arxiv.org/pdf/2205.14135v2#page=20) | 20 | Appendix B Algorithm 3 | **Dense backward** · Derive the score gradient from the row differential |
| [Dao et al. 21](https://arxiv.org/pdf/2205.14135v2#page=21) | 21 | Appendix B Algorithm 4 | **Tiled backward** · Compare all three derivatives against dense autograd |

## Tiles 06

**67 · When does the kernel change?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.10 | **Feature similarity** · Compare both evaluation orders of a positive kernel |
| [Dao et al. 5](https://arxiv.org/pdf/2205.14135v2#page=5) | 5 | Theorem 1 | **Exactness** · Construct two keys with different softmax and kernel reads |

## Predictions 01

**70 · From tokens to predictions**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 217](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=231) | 231 | Fig. 12.8 panels a to c and caption | **Adjacent merges** · Count four occurrences of g followed by o and update the length |
| [Prince 219](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=233) | 233 | Fig. 12.9 | **Embedding lookup** · Transpose a one-hot lookup and count reserved rows under both rules |

## Predictions 02

**71 · What can counts predict?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 378](https://doi.org/10.1007/978-3-031-45468-4_12) | 394 | Eq. 12.28 | **Bag model** · Fit the five ordinary words at fixed lengths |
| [Bishop 379](https://doi.org/10.1007/978-3-031-45468-4_12) | 395 | Eqs. 12.31–32 | **History length** · Sum conditional degrees of freedom and compare with shared rows |
| [Errata 4](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=4) | 4 | Page 379 after Eq. 12.32 | **Trigram correction** · Use both preceding words in the trigram conditional |
| [Bishop 405](https://doi.org/10.1007/978-3-031-45468-4_12) | 421 | Exercises 12.11–13 and Eq. 12.46 | **Fitted counts and endings** · Count only eligible histories and contrast normalized rows with eventual termination |

## Predictions 03

**73 · Which word is the answer?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 222](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=236) | 236 | Eq. 12.14 | **Chain rule** · Factor a string into prefix conditionals |
| [Prince 223](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=237) | 237 | Eq. 12.15 and Section 12.7.2 | **Sequence likelihood** · Apply the fixed-length product to the sequence extended by STOP |
| [Prince 224](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=238) | 238 | Fig. 12.12 | **Shifted causal targets** · Identify eight scored positions and perturb a future token |
| [Bishop 383](https://doi.org/10.1007/978-3-031-45468-4_12) | 399 | Eq. 12.33 | **Vocabulary projection** · Trace eight features into three logits per input |

## Predictions 04

**76 · When do we put the pencil down?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 380](https://doi.org/10.1007/978-3-031-45468-4_12) | 396 | Fig. 12.13 | **Recurrent state** · Carry the hidden state between successive inputs |
| [Bishop 381](https://doi.org/10.1007/978-3-031-45468-4_12) | 397 | Fig. 12.14 | **Feedback** · Feed the previous draw back after START |
| [Bishop 386](https://doi.org/10.1007/978-3-031-45468-4_12) | 402 | Section 12.3.2 and Eq. 12.34 | **Sequence search** · Find the threshold where a greedy decision becomes optimal |
| [Bishop 405](https://doi.org/10.1007/978-3-031-45468-4_12) | 421 | Exercises 12.14–15 | **Sampling and greedy search** · Enumerate the four leaves and recover both conditionals |
| [Bishop 406](https://doi.org/10.1007/978-3-031-45468-4_12) | 422 | Exercise 12.15 table and first sentence | **Corrected winning sequence** · Check total mass before deriving conditionals. Renormalizing the printed entries still makes greedy choose BA |
| [Errata 5](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=5) | 5 | Page 406 first line | **Winning pair** · Check the corrected token order BA |

## Predictions 05

**78 · Who may see the missing word?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 220](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=234) | 234 | Fig. 12.10 | **Masked training** · Change only the hidden label and rebuild the corrupted input |
| [Prince 221](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=235) | 235 | Fig. 12.11 | **Transfer** · Choose between a summary vector and a shared per-token classifier |
| [Prince 226](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=240) | 240 | Fig. 12.13 | **Paired sequences** · Separate bidirectional source and causal target paths |
| [Prince 227](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=241) | 241 | Fig. 12.14 and closing paragraph of Section 12.8 | **Cross-attention** · Transpose the source-key by target-query grid and apply the chapter scale |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.6 | **Pretraining objectives** · Distinguish reconstruction from discrimination and control two shortcuts |
| [Aggarwal 271](https://doi.org/10.1007/978-3-031-29642-0_8) | 287 | Fig. 8.4 | **Recurrent language model** · Place a separator between the source and target |
| [Aggarwal 304](https://doi.org/10.1007/978-3-031-29642-0_8) | 320 | Exercises 7 and 11 | **Translation data** · Initialize from monolingual fits and align each next-token label |

## Decoder 01

**82 · A decoder in four numbers**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 215](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=229) | 229 | Fig. 12.6 and Eq. 12.12 | **Independent reads** · Concatenate two distinct reads before projecting back to four features |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Eq. 12.21 | **Normalized attention input** · Apply the gain before the projections and leave the skip intact |

## Decoder 02

**83 · The answer takes a shortcut**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Eq. 12.21 | **First residual** · Add the untouched word to the projected read |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Eq. 12.23 | **Row network** · Silence a single active unit and follow the changed mean into the logits |
| [Prince 216](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=230) | 230 | Fig. 12.7 | **Order of operations** · Locate both normalizations relative to the additions |
| [Bishop 383](https://doi.org/10.1007/978-3-031-45468-4_12) | 399 | Eq. 12.33 | **Readout** · Reduce four normalized features to three next-word scores |

## Decoder 03

**84 · The word before “go”**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 443](https://doi.org/10.1007/978-3-031-29642-0_12) | 457 | Fig. 12.5 panel b and Eq. 12.2 | **Translated context** · Replace the source sequence by the available prefix |
| [Aggarwal 444](https://doi.org/10.1007/978-3-031-29642-0_12) | 458 | Eqs. 12.3–4 | **Weighted states** · Compare a signed value with its positive mass |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Exercise 7 | **Autoregressive read** · Change the previous word and reverse the decision for the same final word |

## Decoder 04

**85 · Which part remembers the address?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 236](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=250) | 250 | Eqs. 12.16–17 | **Position in the score** · Hold contents fixed and compare one shifted map with two and three |

## Decoder 05

**86 · Three corrections to one answer**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Eq. 12.21 | **Two branches** · Count two heads per block and retain the input skip |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Eq. 12.23 and following paragraph | **Stacking** · Pass one block output to another independently initialized block |
| [Bishop 383](https://doi.org/10.1007/978-3-031-45468-4_12) | 399 | Section 12.3.1 and Eq. 12.33 | **Next-token loss** · Pool the three copies of a single prefix in a batch of eight targets |

## Decoder 06

**87 · A triangle in the wrong corner**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 384](https://doi.org/10.1007/978-3-031-45468-4_12) | 400 | Figure 12.15 and masking paragraph below it | **Masking** · Keep position offsets correct while corrupting key visibility |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental self-attention | **Incremental queries** · Test all eight partitions of four inputs |

## Decoder 07

**88 · Correcting the first “go”**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.7 | **One more token** · Distinguish appending a token from editing an earlier one |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental self-attention | **Stored prefix** · Compare first and second block cached values after a correction |

## Decoder 08

**89 · What costs 1,024 bytes?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental self-attention | **Cache elements** · Sum the tensor payload by layer |
| [Shazeer 5](https://arxiv.org/pdf/1911.02150v1#page=5) | 5 | Section 3 | **Shared projections** · Distinguish narrower independent heads from shared keys and values |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Exercise 2 | **Work per query** · Count only score and value multiplications for the fifth query |

## Stability 01

**92 · The same message, two seats over**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 213](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=227) | 227 | Fig. 12.5 and Section 12.3.1 | **Position grid** · Transpose a column-token grid into sixteen rows and inspect the slowest pair |
| [Bishop 372](https://doi.org/10.1007/978-3-031-45468-4_12) | 388 | Eq. 12.25 | **Frequency assignment** · Translate sine-first coordinates into cosine-first pairs |
| [Bishop 373](https://doi.org/10.1007/978-3-031-45468-4_12) | 389 | Fig. 12.10 | **Grid axes** · Identify rows and feature pairs before reading off the two endpoints |
| [Vaswani et al. 6](https://arxiv.org/pdf/1706.03762v7#page=6) | 6 | Section 3.5 | **Base rate** · Compute all four rates at width eight |

## Stability 02

**93 · A change the softmax misses**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 213](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=227) | 227 | Section 12.3.1 | **Absolute address** · Observe the common shift of both scores |
| [Prince 214](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=228) | 228 | Section 12.3.1 | **Relative information** · Keep the distance fixed while moving both tokens |
| [Prince 236](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=250) | 250 | Eq. 12.17 | **Address in scores** · Use fixed diagnostic values to expose the weight |
| [RoFormer 5](https://arxiv.org/pdf/2104.09864v5#page=5) | 5 | Eq. 16 | **Rotary relative product** · Compute the two odds at three origins |
| [Press 5](https://arxiv.org/pdf/2108.12409v2#page=5) | 5 | Fig. 3 and slope discussion | **Linear penalty** · Subtract half the gap on visible keys |

## Stability 03

**94 · Twice as much room**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [RoFormer 4](https://arxiv.org/pdf/2104.09864v5#page=4) | 4 | Section 3.2.1 | **Complex rotation** · Find the first repeated phase |
| [RoFormer 5](https://arxiv.org/pdf/2104.09864v5#page=5) | 5 | Eqs. 14–16 | **Paired rotations** · Cancel a common origin shift |
| [Chen 4](https://arxiv.org/pdf/2306.15595v2#page=4) | 4 | Eq. 4 | **Position interpolation** · Distinguish the continuous interval from the integer training grid |

## Stability 04

**95 · Where did the extra unit go?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Eqs. 12.20–21 | **Residual placement** · Move a normalization around a single addition |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Eqs. 12.22–23 | **Second branch** · Track a shared shift through the row network |
| [Xiong 4](https://arxiv.org/pdf/2002.04745v2#page=4) | 4 | Table 1 | **Architecture comparison** · Identify the normalization at the end of the stack |
| [Xiong 5](https://arxiv.org/pdf/2002.04745v2#page=5) | 5 | Discussion of pre-normalization | **Training qualifications** · Distinguish a local identity from convergence claims |

## Stability 05

**96 · A meter that keeps the mean**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Zhang 3](https://arxiv.org/pdf/1910.07467v1#page=3) | 3 | Eq. 4 | **RMS divisor** · Recover the mean square and test a constant row with a stabilizer |
| [Aggarwal 282](https://doi.org/10.1007/978-3-031-29642-0_8) | 298 | Section 8.3.1 single-instance statistics and Eq. 8.7 | **Normalizing one record** · Check which operation erases a common shift |

## Stability 06

**97 · Would we learn the same weights?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 281](https://doi.org/10.1007/978-3-031-29642-0_8) | 297 | Section 8.3.1 opening paragraph on mini-batch statistics | **Batch statistics** · Change one example and inspect the other normalized rows |
| [Aggarwal 282](https://doi.org/10.1007/978-3-031-29642-0_8) | 298 | Gain and bias in Eq. 8.7 | **Featurewise gains** · Fix the original targets and refit only two coefficients per feature |
| [Aggarwal 304](https://doi.org/10.1007/978-3-031-29642-0_8) | 320 | Section 8.10 exercise 9 | **Rescaled training data** · Compare full and subset scaling and two recenterings against least squares |

## Stability 07

**98 · How sure can one head be?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Henry 3](https://arxiv.org/pdf/2010.04245v1#page=3) | 3 | Eqs. 3–5 | **Scaled cosine** · Hold the scale fixed and bound a single visible probability |

## Stability 08

**99 · A room full of right angles**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.8 | **Uniform directions** · Identify the distribution of the second direction given the first |
| [Bishop 405](https://doi.org/10.1007/978-3-031-45468-4_12) | 421 | Exercise 12.8 continuation | **Orthonormal basis** · Bound the tail and show why copied keys violate the hypothesis |

## Stability 09

**100 · A gate that changes the sign**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer (GLU) 2](https://arxiv.org/pdf/2002.05202v1#page=2) | 2 | Eq. 6 and width discussion | **Gated feed-forward layer** · Reverse the value sign and check the nearest integer budgets |

## Stability 10

**101 · The fourth message again**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Chen 4](https://arxiv.org/pdf/2306.15595v2#page=4) | 4 | Eq. 4 | **Position intervention** · Score the familiar and novel positions separately on one frozen decoder |
| [Xiong 4](https://arxiv.org/pdf/2002.04745v2#page=4) | 4 | Table 1 | **Layer placement** · Move branch normalizations and keep the exit normalization |
| [Zhang 3](https://arxiv.org/pdf/1910.07467v1#page=3) | 3 | Eq. 4 | **Gain without centering** · Reuse the initial gains with no offsets |
| [Henry 3](https://arxiv.org/pdf/2010.04245v1#page=3) | 3 | Eq. 5 | **Cosine logits** · Set the per-head scale to two instead of fitting it |
| [Shazeer (GLU) 2](https://arxiv.org/pdf/2002.05202v1#page=2) | 2 | Eq. 6 | **Two input paths** · Copy the up projection into the gate and hold hidden width fixed |

## Inference 01

**104 · One notebook, two answers**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 5](https://arxiv.org/pdf/1911.02150v1#page=5) | 5 | Section 3 Multi-Query Attention | **Shared lists** · Reverse a scalar query without replacing the values |
| [Bishop 368](https://doi.org/10.1007/978-3-031-45468-4_12) | 384 | Algorithm 12.2 | **Head outputs** · Keep a separate query and output for each head |
| [Errata 4](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=4) | 4 | Page 368 both Algorithm 12.2 corrections | **Concatenation index** · Distinguish the number of tokens from the number of heads |

## Inference 02

**105 · Who owns the keys?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [GQA 2](https://arxiv.org/pdf/2305.13245v3#page=2) | 2 | Figure 2 and Section 2.2 | **Group routing** · Route four heads to four or two or one list |
| [Shazeer 5](https://arxiv.org/pdf/1911.02150v1#page=5) | 5 | Section 3 | **Shared projection** · Preserve all four query projections |
| [Shazeer 6](https://arxiv.org/pdf/1911.02150v1#page=6) | 6 | Section 3.1 | **Storage and work** · Separate cache payload from score array size |

## Inference 03

**106 · A fair test for a smaller cache**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | MultiheadSelfAttentionIncremental before Section 2.4.1 | **Incremental reads** · Compare all eight packet partitions |
| [GQA 1](https://arxiv.org/pdf/2305.13245v3#page=1) | 1 | Figure 1 and Section 2.1 | **Checkpoint conversion** · Use a fixed projection selection instead of mean pooling |
| [GQA 2](https://arxiv.org/pdf/2305.13245v3#page=2) | 2 | Figure 2 | **Grouping** · Repeat selected projections only in a separate reference |

## Inference 04

**107 · A list that stores neither**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [DeepSeek 7](https://arxiv.org/pdf/2405.04434v5#page=7) | 7 | Section 2.1.2 equations 9–11 and absorption paragraph | **Joint compression** · Factor keys and values through a shared row |
| [Bishop 368](https://doi.org/10.1007/978-3-031-45468-4_12) | 384 | Paragraph before Section 12.1.7 | **Value product** · Reassociate the value expansion with the read |

## Inference 05

**108 · The rotation in the way**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [DeepSeek 8](https://arxiv.org/pdf/2405.04434v5#page=8) | 8 | Section 2.1.3 equations 14–19 | **Position dependence** · Rotate identical expanded keys at two positions |
| [DeepSeek 9](https://arxiv.org/pdf/2405.04434v5#page=9) | 9 | Table 1 | **Latent cache budget** · Compare latent and rotary widths with one and two groups |

## Inference 06

**109 · What lives past the next word?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Online 3](https://arxiv.org/pdf/1805.02867v2#page=3) | 3 | Algorithm 3 and Theorem 1 | **Tile rescaling** · Restore a common exponential scale |
| [Dao et al. 5](https://arxiv.org/pdf/2205.14135v2#page=5) | 5 | Algorithm 1 and Theorem 1 | **Exact tile traversal** · Change tile boundaries on a three-key row |
| [Dao et al. 6](https://arxiv.org/pdf/2205.14135v2#page=6) | 6 | Section 3.2 Theorem 2 and Section 3.3 block mask | **Mask and storage** · Distinguish teaching workspace from device traffic |

## Inference 07

**110 · Which voices reach the last row?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 228](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=242) | 242 | Figure 12.15 panels a to h | **Interaction graphs** · Contrast local and dilated access with collector rows and broadcast columns |
| [Beltagy 3](https://arxiv.org/pdf/2004.05150v2#page=3) | 3 | Figure 2 | **Local and global patterns** · Pin the first key without adding future access |
| [Beltagy 4](https://arxiv.org/pdf/2004.05150v2#page=4) | 4 | Dilated Sliding Window and Global Attention | **Global attention** · Check whether a signal can reach both parities |

## Inference 08

**111 · Turn the image on its side**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.8 | **Two image patterns** · Count a tiled image and a relay graph including self edges |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.9 | **Patch and channel costs** · Compare the two full products and find the crossover |
| [Prince 238](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=252) | 252 | From pixels to video (DaViT paragraph) | **DaViT context** · Distinguish spatial windows from channel groups |
| [DaViT 6](https://arxiv.org/pdf/2204.03645v1#page=6) | 6 | Spatial Window Attention equation 2 | **Spatial windows** · Count only the two attention products |
| [DaViT 7](https://arxiv.org/pdf/2204.03645v1#page=7) | 7 | Channel Group Attention equation 3 and complexity analysis | **Grouped channels** · Match window area to channel group width |

## Inference 09

**112 · A classifier in the notebook**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 216](https://doi.org/10.1007/978-3-031-29642-0_6) | 232 | Equation 6.1 | **Prototype similarity** · Expand a Gaussian with common bandwidth |
| [Aggarwal 217](https://doi.org/10.1007/978-3-031-29642-0_6) | 233 | Figure 6.1 and output layer | **Output bias** · Check the winning class before and after normalization |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Section 12.10 exercise 10 | **RBF classifier** · Use sampled centers and compare normalized votes with a signed expansion |
| [Linear 3](https://arxiv.org/pdf/2006.16236v3#page=3) | 3 | Section 3.2 equations 4–6 | **Kernel similarities** · Identify positivity and denominator assumptions |

## Inference 10

**113 · Close the notebook**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.10 | **Feature expansion** · Compute degree one and degree three on the same inputs |
| [Linear 4](https://arxiv.org/pdf/2006.16236v3#page=4) | 4 | Section 3.3 Causal Masking equations 8–12 | **Prefix state** · Compare a running state against an explicit matrix and exhibit a collision |

## Routing 01

**116 · Four places for four readings**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 216](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=230) | 230 | Fig. 12.7 and Eq. 12.13 | **Independent feed-forward path** · Transpose token columns and isolate the second residual before normalization |
| [Fedus et al. 5](https://arxiv.org/pdf/2101.03961v3#page=5) | 5 | Fig. 2 | **Replacement branch** · Keep the residual while replacing the shared FFN |
| [Fedus et al. 6](https://arxiv.org/pdf/2101.03961v3#page=6) | 6 | Fig. 3 | **Empty slots** · Trace a skipped update with room at another expert |

## Routing 02

**117 · What did the router choose?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [MoE 3](https://arxiv.org/pdf/1701.06538v1#page=3) | 3 | Section 2 Eq. 1 | **Sparse sum** · Recover the single nonzero term |
| [Fedus et al. 5](https://arxiv.org/pdf/2101.03961v3#page=5) | 5 | Eqs. 1 and 2 | **Expert probabilities** · Transpose the input and add two explicit biases |

## Routing 03

**118 · Who gets the empty place?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Fedus et al. 6](https://arxiv.org/pdf/2101.03961v3#page=6) | 6 | Fig. 3 | **Unused capacity** · Compare factors one and one and a half |
| [Fedus et al. 7](https://arxiv.org/pdf/2101.03961v3#page=7) | 7 | Section 2.2 Eq. 3 and following text | **Residual on overflow** · Keep token c even when no expert runs |

## Routing 04

**119 · Eight weights, six in use**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Fedus et al. 4](https://arxiv.org/pdf/2101.03961v3#page=4) | 4 | Section 2 opening | **Stored parameters** · Separate trainable scalars from operations and timing |
| [MoE 3](https://arxiv.org/pdf/1701.06538v1#page=3) | 3 | Section 2 after Eq. 1 | **Skipped networks** · Log calls to unused modules |

## Routing 05

**120 · Can a choice learn from a mistake?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Fedus et al. 5](https://arxiv.org/pdf/2101.03961v3#page=5) | 5 | Eq. 2 | **Gate derivative** · Check the selected probability with a finite difference |
| [Fedus et al. 6](https://arxiv.org/pdf/2101.03961v3#page=6) | 6 | Opening paragraph | **Top one** · Normalize before selecting |

## Routing 06

**121 · Count the slips still waiting**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Fedus et al. 7](https://arxiv.org/pdf/2101.03961v3#page=7) | 7 | Eqs. 4-6 and following paragraph | **Auxiliary objective** · Supply a feasible imbalanced example with penalty below one |
| [Fedus et al. 8](https://arxiv.org/pdf/2101.03961v3#page=8) | 8 | Paragraph before Section 2.3 | **Differentiated operand** · Keep hard assignments fixed and vary one logit |

## Routing 07

**122 · Two bets with the same mean**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 362](https://doi.org/10.1007/978-3-031-45468-4_12) | 378 | Section 12.1.3 final paragraph on page | **One value or a blend** · Separate single-value retrieval from stochastic sampling |
| [Aggarwal 440](https://doi.org/10.1007/978-3-031-29642-0_12) | 454 | Paragraph above Section 12.2.3 | **Two training rules** · Apply loss before or after averaging |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Exercise 1 | **Hard versus soft** · Derive opposite slopes with equal expected outputs |

## Routing 08

**123 · What a single draw can tell us**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 440](https://doi.org/10.1007/978-3-031-29642-0_12) | 454 | Discussion following Fig. 12.3 | **Sampled learning** · Enumerate the score estimator with and without a baseline |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Exercise 1 | **Training exercise** · Distinguish selected probability from the sampled loss gradient |
| [Prince 213](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=227) | 227 | Section 12.3.1 opening | **Row symmetry** · Carry IDs through all permutations |
| [Prince 224](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=238) | 238 | Fig. 12.12 | **Future labels** · Append a later competitor with a causal mask in place |

## Vision 01

**126 · Where is the bright corner?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 231](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=245) | 245 | Fig. 12.17 | **Shared patch embedding** · Separate reversible flattening from a projection with a blind direction |

## Vision 02

**127 · A fifth slip**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 231](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=245) | 245 | Fig. 12.17 | **Readout token** · Distinguish a class row from a mean over patch rows |

## Vision 03

**128 · A seam in the picture**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 231](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=245) | 245 | Fig. 12.18 | **Multiscale windows** · Isolate the grid shift from the merging of tokens |
| [Liu et al. 5](https://arxiv.org/pdf/2103.14030v1#page=5) | 5 | Fig. 4 and efficient batch computation | **Cyclic packing** · Compare central and corner outputs with a direct clipped partition |

## Vision 04

**129 · Which pixels have happened?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 230](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=244) | 244 | Fig. 12.16 and caption | **Raster generation** · Shift the input even with an inclusive causal mask |
| [Aggarwal 304](https://doi.org/10.1007/978-3-031-29642-0_8) | 320 | Ex. 12 | **Spatial recurrence** · Trace two paths from the top left and a missing diagonal dependency |

## Vision 05

**130 · Moving a picture by moving the ruler**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 441](https://doi.org/10.1007/978-3-031-29642-0_12) | 455 | Fig. 12.4 and interpolation | **Sampling grid** · Use output locations to query the source with zero padding |
| [Aggarwal 442](https://doi.org/10.1007/978-3-031-29642-0_12) | 456 | Section 12.2.3 | **Affine factors** · Check column-vector rotation and translation against row coordinates |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Ex. 8 | **Allowed motions** · Exclude reflections and anisotropy separately |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Ex. 9 | **Blank region** · Translate by one row in a two-row image |

## Vision 06

**131 · A dimmer with a memory**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 485](https://doi.org/10.1007/978-3-031-29642-0_12) | 499 | Ex. 12 | **Channel and spatial attention** · Recompute the brightness gate after the fixed sampler |
| [Aggarwal 441](https://doi.org/10.1007/978-3-031-29642-0_12) | 455 | Fig. 12.4 | **Spatial localization** · Distinguish a learned grid from the frozen map in the comparison |
| [Aggarwal 338](https://doi.org/10.1007/978-3-031-29642-0_9) | 354 | Section 9.4.6 | **Channel selection** · Use channel averages and identify the added output bias |
| [Aggarwal 339](https://doi.org/10.1007/978-3-031-29642-0_9) | 355 | Fig. 9.12 | **Excitation block** · Check that a gate is shared across sites in its channel |

## Graphs 01

**134 · Cut the card apart**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 415](https://doi.org/10.1007/978-3-031-45468-4_13) | 431 | Algorithm 13.1 | **Parallel updates** · Preserve the previous states until all receivers have read |
| [Aggarwal 366](https://doi.org/10.1007/978-3-031-29642-0_10) | 382 | Fig. 10.2 | **Information paths** · Track the last node through simultaneous rounds |
| [Prince 250](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=264) | 264 | Fig. 13.7 | **Self contribution** · Stack nodes as rows and include self exactly once |

## Graphs 02

**135 · Two ways to divide by three**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 416](https://doi.org/10.1007/978-3-031-45468-4_13) | 432 | Eqs. 13.12-14 | **Aggregation** · Distinguish degree at the sender from degree at the receiver |
| [Aggarwal 369](https://doi.org/10.1007/978-3-031-29642-0_10) | 385 | Eqs. 10.4-5 | **Symmetric normalization** · Check the fixed vector on an irregular graph |

## Graphs 03

**136 · Move the strings too**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 246](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=260) | 260 | Fig. 13.5 | **Relabeling** · Move both axes of the adjacency |
| [Bishop 412](https://doi.org/10.1007/978-3-031-45468-4_13) | 428 | Eqs. 13.4-7 | **Equivariance** · Distinguish row predictions from invariant readout |
| [Bishop 418](https://doi.org/10.1007/978-3-031-45468-4_13) | 434 | Eqs. 13.18-19 | **Stacked updates** · Use shared parameters through the permutation argument |
| [Errata 5](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=5) | 5 | Entry for p. 418 | **First printing** · Read the weight collection as a set of weights |

## Graphs 04

**137 · Can the receiver change its mind?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 260](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=274) | 274 | Eqs. 13.23-24 | **Local scores** · Normalize only over neighbors and the retained self |
| [Bishop 421](https://doi.org/10.1007/978-3-031-45468-4_13) | 437 | Eqs. 13.24-28 | **Graph attention** · Separate additive ranking from the bilinear alternative |

## Multimodal 01

**140 · Ask the picture two questions**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 227](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=241) | 241 | Fig. 12.14 | **Two input streams** · Transpose to word queries and visual key rows |
| [Aggarwal 440](https://doi.org/10.1007/978-3-031-29642-0_12) | 454 | Fig. 12.3 | **Visual context** · Distinguish the original caption model from our two fixed queries |

## Multimodal 02

**141 · Whose order is it?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 227](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=241) | 241 | Fig. 12.14 | **Rectangular read** · Move patch values with keys and mask columns |
| [Bishop 412](https://doi.org/10.1007/978-3-031-45468-4_13) | 428 | Eqs. 13.4-7 | **Independent renamings** · Use two independent permutations instead of a conjugation |

## Multimodal 03

**142 · Two captions in a drawer**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Radford et al. 5](https://arxiv.org/pdf/2103.00020v1#page=5) | 5 | Fig. 3 projections | **Joint space** · Use nonzero unit vectors and an explicit positive scale |
| [Radford et al. 5](https://arxiv.org/pdf/2103.00020v1#page=5) | 5 | Fig. 3 loss | **Symmetric contrast** · Check both axes on an asymmetric batch |

## Multimodal 04

**143 · An unseen translation**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 304](https://doi.org/10.1007/978-3-031-29642-0_8) | 320 | Ex. 10 | **Shared code** · Recover an unseen pair through two aligned dictionaries |
| [Radford et al. 5](https://arxiv.org/pdf/2103.00020v1#page=5) | 5 | Fig. 3 diagonal labels | **Duplicate descriptions** · Check the two-way tie for a deterministic encoder |

## Books and corrections

- Simon J. D. Prince, [Understanding Deep Learning](https://udlbook.github.io/udlbook/) · Draft dated 2026-02-08
- Christopher M. Bishop with Hugh Bishop, [Deep Learning: Foundations and Concepts](https://doi.org/10.1007/978-3-031-45468-4) · 2024, first-printing errors confirmed in chapter 12
- Charu C. Aggarwal, [Neural Networks and Deep Learning: A Textbook](https://doi.org/10.1007/978-3-031-29642-0) · 2nd edition, corrected publication 2023
- Leonid Berlyand and Pierre-Emmanuel Jabin, [Mathematics of Deep Learning](https://doi.org/10.1515/9783112218211) · 2nd revised and extended edition, 2026
- Christopher Bülte et al. (eds.), [Theoretical Foundations of Deep Learning](https://doi.org/10.1007/978-3-032-19919-5) · 2027 copyright imprint
- Christopher M. Bishop and Hugh Bishop, [Corrections to the first printing](https://www.bishopbook.com/) · 2025-07-12

## Papers

- Vaswani et al., [Attention Is All You Need](https://arxiv.org/abs/1706.03762v7) · 1706.03762v7
- Su et al., [RoFormer — Enhanced Transformer with Rotary Position Embedding](https://arxiv.org/abs/2104.09864v5) · 2104.09864v5
- Noam Shazeer, [Fast Transformer Decoding — One Write-Head is All You Need](https://arxiv.org/abs/1911.02150v1) · 1911.02150v1
- Ainslie et al., [GQA — Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints](https://arxiv.org/abs/2305.13245v3) · 2305.13245v3
- Milakov and Gimelshein, [Online normalizer calculation for softmax](https://arxiv.org/abs/1805.02867v2) · 1805.02867v2
- Dao et al., [FlashAttention - Fast and Memory-Efficient Exact Attention with IO-Awareness](https://arxiv.org/abs/2205.14135v2) · 2205.14135v2
- Devlin et al., [BERT - Pre-training of Deep Bidirectional Transformers for Language Understanding](https://arxiv.org/abs/1810.04805v2) · 1810.04805v2
- Zhang and Sennrich, [Root Mean Square Layer Normalization](https://arxiv.org/abs/1910.07467v1) · 1910.07467v1
- Noam Shazeer, [GLU Variants Improve Transformer](https://arxiv.org/abs/2002.05202v1) · 2002.05202v1
- Henry et al., [Query-Key Normalization for Transformers](https://arxiv.org/abs/2010.04245v1) · 2010.04245v1
- Chen et al., [Extending Context Window of Large Language Models via Position Interpolation](https://arxiv.org/abs/2306.15595v2) · 2306.15595v2
- Xiong et al., [On Layer Normalization in the Transformer Architecture](https://arxiv.org/abs/2002.04745v2) · 2002.04745v2
- Press et al., [Train Short, Test Long: Attention with Linear Biases Enables Input Length Extrapolation](https://arxiv.org/abs/2108.12409v2) · 2108.12409v2
- DeepSeek-AI, [DeepSeek-V2: A Strong, Economical, and Efficient Mixture-of-Experts Language Model](https://arxiv.org/abs/2405.04434v5) · 2405.04434v5
- Katharopoulos et al., [Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention](https://arxiv.org/abs/2006.16236v3) · 2006.16236v3
- Beltagy et al., [Longformer: The Long-Document Transformer](https://arxiv.org/abs/2004.05150v2) · 2004.05150v2
- Ding et al., [DaViT: Dual Attention Vision Transformers](https://arxiv.org/abs/2204.03645v1) · 2204.03645v1
- Shazeer et al., [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](https://arxiv.org/abs/1701.06538v1) · 1701.06538v1
- Fedus et al., [Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity](https://arxiv.org/abs/2101.03961v3) · 2101.03961v3
- Liu et al., [Swin Transformer: Hierarchical Vision Transformer using Shifted Windows](https://arxiv.org/abs/2103.14030v1) · 2103.14030v1
- Radford et al., [Learning Transferable Visual Models From Natural Language Supervision](https://arxiv.org/abs/2103.00020v1) · 2103.00020v1

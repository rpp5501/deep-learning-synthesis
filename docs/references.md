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
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Section 12.1.5 / Eq. 12.14 | **Scaled scores** · Match PyTorch forward pass and gradients |

## Attention 03

**4 · Two ways to store tokens**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 214](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=228) | 228 | Section 12.3.2 / Eq. 12.9 | **Column tokens** · Transpose all three projections and test a rectangular input |
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Section 12.1.5 / Eq. 12.14 | **Row convention** · Transpose the product and track the normalization axis |

## Attention 04

**5 · Why a square root?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.4 | **Variance of the score** · Identify which independence hypotheses delete the cross terms |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.4 | **Softmax sensitivity** · Check derivative for two keys and a shared shift |
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Section 12.1.5 | **Scaling factor** · Check why the denominator depends on the key width |
| [Prince 214](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=228) | 228 | Section 12.3.2 | **Scaled scores** · Compare the scale in column notation |

## Attention 05

**6 · When order matters**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Berlyand & Jabin 130](https://doi.org/10.1515/9783112218211-011) | 139 | Section 11.6 / Definition 11.6.1 | **Translations versus permutations** · Separate cyclic shifts from general permutations |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.3 | **Permutation equivariance** · Compare fixed and transported causal masks |

## Attention 06

**7 · Does orthogonality imply copying?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.3 | **Orthogonal inputs** · Compare equal norms with exponential growth |
| [Errata 5](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=5) | 5 | Correction to exercise 12.3 | **Limit qualification** · Separate convergence of weights and outputs |
| [Bishop 362](https://doi.org/10.1007/978-3-031-45468-4_12) | 378 | Section 12.1.2 / Eq. 12.2 | **Value mixture** · Separate convergence of weights from convergence of the vectors |
| [Bishop 363](https://doi.org/10.1007/978-3-031-45468-4_12) | 379 | Section 12.1.3 / Eq. 12.5 | **Normalized scores** · Inspect the weight on the other orthogonal input |

## Attention 07

**8 · A readout becomes a velocity**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Chemnitz et al. 98](https://doi.org/10.1007/978-3-032-19919-5_3) | 111 | Section 3.4.3 / Eq. 3.50 | **Continuous depth** · Use unequal scores to expose a constant denominator |

## Recurrence 01

**11 · What survives the last step?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 268](https://doi.org/10.1007/978-3-031-29642-0_8) | 284 | Section 8.2 / Fig. 8.2 | **Shared transition** · Unroll the loop without introducing new trainable weights |
| [Bishop 380](https://doi.org/10.1007/978-3-031-45468-4_12) | 396 | Section 12.2.5 / Fig. 12.13 | **State passed along a sequence** · Check the three-step state against the weighted sum |

## Recurrence 02

**12 · Count every use of a weight**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 273](https://doi.org/10.1007/978-3-031-29642-0_8) | 289 | Section 8.2.2 Eq. 8.3 | **Loss terms at several steps** · Add the local residual in exercise 2 with squared losses |
| [Aggarwal 274](https://doi.org/10.1007/978-3-031-29642-0_8) | 290 | Section 8.2.2 step iii | **Shared weight gradient** · Compare the sum over uses with a finite difference |
| [Aggarwal 274](https://doi.org/10.1007/978-3-031-29642-0_8) | 290 | Section 8.2.2 / Truncated Backpropagation Through Time | **Truncated BPTT** · Detach the second state and compare forward value and slope |
| [Aggarwal 279](https://doi.org/10.1007/978-3-031-29642-0_8) | 295 | Section 8.3 / Eq. 8.6 | **Products of local derivatives** · Compare one half with two for the linear update |

## Recurrence 03

**13 · Can the receiver choose to keep?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 286](https://doi.org/10.1007/978-3-031-29642-0_8) | 302 | Section 8.5 gate and cell displays | **LSTM gates and cell update** · Distinguish the proposed increment from the stored state |
| [Aggarwal 287](https://doi.org/10.1007/978-3-031-29642-0_8) | 303 | Section 8.5 / Eq. 8.9 | **Direct cell derivative** · Include the indirect candidate path in exercise 3 |
| [Aggarwal 288](https://doi.org/10.1007/978-3-031-29642-0_8) | 304 | Section 8.6 display before Eq. 8.10 | **GRU reset and update gates** · Reset the candidate input while keeping the old-state path |

## Recurrence 04

**14 · A decoder with one clue**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 381](https://doi.org/10.1007/978-3-031-45468-4_12) | 397 | Section 12.2.5 / Fig. 12.14 | **Autoregressive decoding** · Follow the start symbol through the first prediction |
| [Bishop 382](https://doi.org/10.1007/978-3-031-45468-4_12) | 398 | Section 12.2.6 bottleneck discussion | **Single summary** · Compare common prefixes after equal final states |
| [Aggarwal 293](https://doi.org/10.1007/978-3-031-29642-0_8) | 309 | Section 8.7.3 / Fig. 8.10 and following paragraph | **Training and generation inputs** · Identify where the previous symbol originates |

## Recurrence 05

**15 · Add the question to the key**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 443](https://doi.org/10.1007/978-3-031-29642-0_12) | 457 | Section 12.2.4 / Fig. 12.5 | **Source states as records** · Expose all three records to the first query |
| [Aggarwal 444](https://doi.org/10.1007/978-3-031-29642-0_12) | 458 | Section 12.2.4 / Eqs. 12.4-12.5 | **Combine state and context** · Separate the weighted sum from the output classifier |
| [Aggarwal 445](https://doi.org/10.1007/978-3-031-29642-0_12) | 459 | Section 12.2.4 / Eqs. 12.6-12.7 and final paragraph | **Additive scoring and timing** · Remove the nonlinearity and check cancellation at fixed support |

## Recurrence 06

**16 · Two questions, three records**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 366](https://doi.org/10.1007/978-3-031-45468-4_12) | 382 | Section 12.1.5 / Eq. 12.14 | **Scaled dot products** · Compare two by three probabilities against the CPU implementation |
| [Bishop 390](https://doi.org/10.1007/978-3-031-45468-4_12) | 406 | Section 12.3.4 | **Source of projections** · Separate target queries from source keys and values |
| [Prince 226](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=240) | 240 | Section 12.8 / Fig. 12.13 | **Target mask** · Keep all valid source positions visible at the first step |
| [Prince 227](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=241) | 241 | Section 12.8 / Fig. 12.14 | **Encoder and decoder projections** · Transpose the token convention and retain two output tokens |

## Recurrence 07

**17 · Which quantity did you change?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Aggarwal 444](https://doi.org/10.1007/978-3-031-29642-0_12) | 458 | Section 12.2.4 / Eq. 12.4 | **Value path** · Distinguish an input perturbation from a value perturbation |
| [Prince 239](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=253) | 253 | Problem 12.4 | **Score path** · Check a shared shift and the derivative of a simultaneous perturbation |

## Blocks 01

**20 · Two ways to get four**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 214](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=228) | 228 | Section 12.3.3 / Eqs. 12.10-11 | **Independent attention maps** · Compare the first two queries under uniform and selective reads |
| [Bishop 367](https://doi.org/10.1007/978-3-031-45468-4_12) | 383 | Section 12.1.5-12.1.6 / Algorithm 12.1 value comment and Eq. 12.18 | **Projected value width** · Multiply X by the value matrix with d_v unequal to D |
| [Errata 4](https://www.bishopbook.com/Concepts_in_Deep_Learning_errata_July_2025.pdf#page=4) | 4 | Page 367 Algorithm 12.1 line 3 | **Output notation** · Delete the output list and distinguish this from the width comment |

## Blocks 02

**21 · Where the heads meet**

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

**22 · Can two heads become one?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 368](https://doi.org/10.1007/978-3-031-45468-4_12) | 384 | Paragraph before section 12.1.7 | **Value and output products** · Rescale a value projection and inversely rescale its output block |
| [Bishop 404](https://doi.org/10.1007/978-3-031-45468-4_12) | 420 | Exercise 12.5 | **Rank limit** · Compare two scalar heads with a single rank-one product |
| [Aggarwal 451](https://doi.org/10.1007/978-3-031-29642-0_12) | 465 | Section 12.2.5.5 paragraph citing reference 335 | **Head pruning** · Separate exact deletion from validation loss after ablation |

## Blocks 04

**23 · What does a token keep?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 216](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=230) | 230 | Fig. 12.7 and section 12.4 | **Feature normalization** · Shift one token and test other rows independently |
| [Bishop 229](https://doi.org/10.1007/978-3-031-45468-4_7) | 246 | Section 7.4.3 / Eqs. 7.58-60 | **Token mean** · Use the row mean mu_n in Eq. 7.59 and check constant rows with positive epsilon |

## Blocks 05

**24 · One network at every token**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Section 12.1.7 / Fig. 12.9 and Eq. 12.22 | **Shared network** · Change only the last input of the feed-forward network |
| [Bishop 371](https://doi.org/10.1007/978-3-031-45468-4_12) | 387 | Section 12.1.7 / Algorithm 12.3 | **Post-LN order** · Follow both residual additions on the first token |
| [Prince 216](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=230) | 230 | Section 12.4 / Eq. 12.13 | **Post-LN columns** · Check the shared network sees a single embedding |

## Blocks 06

**25 · Move the normalization**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Section 12.1.7 / Eqs. 12.20-21 | **Attention order** · Recompute both heads using the normalized input |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Section 12.1.7 / Eqs. 12.22-23 | **Feed-forward order** · Check whether the hidden unit activates in each order |

## Blocks 07

**26 · What can a skip path guarantee?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 369](https://doi.org/10.1007/978-3-031-45468-4_12) | 385 | Section 12.1.7 / Eq. 12.21 | **Shift symmetry** · Add a separate constant to one row and compare before and after a final normalization |
| [Bishop 370](https://doi.org/10.1007/978-3-031-45468-4_12) | 386 | Section 12.1.7 / Eq. 12.23 | **Jacobian cancellation** · Test a centered direction at zero under a negative half identity branch |

## Position 01

**29 · How a token knows its place**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Prince 213](https://github.com/udlbook/udlbook/releases/download/v5.0.3/UnderstandingDeepLearning_02_09_26_C.pdf#page=227) | 227 | Section 12.3.1 / Fig. 12.5 | **Absolute and relative features** · Compare positions of repeated tokens |
| [Bishop 374](https://doi.org/10.1007/978-3-031-45468-4_12) | 390 | Section 12.1.9 / Discussion of Eq. 12.25 | **Position as a linear shift** · Apply the angle sum rule |
| [Vaswani et al. 6](https://arxiv.org/pdf/1706.03762v7#page=6) | 6 | Section 3.5 | **Sinusoidal code** · Separate extrapolation of a function from quality at long lengths |

## Position 02

**30 · Rotate the question and the key**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [RoFormer 5](https://arxiv.org/pdf/2104.09864v5#page=5) | 5 | Eqs. 14-16 | **Rotary identity** · Shift both positions and test an oscillatory example |

## Position 03

**31 · One head, now in order**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Bishop 384](https://doi.org/10.1007/978-3-031-45468-4_12) | 400 | Section 12.3.1 / Decoder masking discussion | **Causal mask** · Compare the first causal output with and without rotation |
| [RoFormer 5](https://arxiv.org/pdf/2104.09864v5#page=5) | 5 | Eq. 16 | **Hand calculation** · Check quarter turns and three scalar reads |

## Decoding 01

**32 · Which work can we keep?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental attention | **Reuse after append** · Compare a cached step with a full forward pass |

## Decoding 02

**33 · A mask with a moving origin**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [Shazeer 4](https://arxiv.org/pdf/1911.02150v1#page=4) | 4 | Incremental attention | **Rectangular visibility** · Append two records after a prefix of length two |
| [Bishop 384](https://doi.org/10.1007/978-3-031-45468-4_12) | 400 | Section 12.3.1 | **Visibility after a prefix** · Write the allowed key indices after two cached tokens |

## Decoding 03

**34 · What fits in the cache?**

| Source | PDF | Passage | What to check |
| --- | ---: | --- | --- |
| [GQA 2](https://arxiv.org/pdf/2305.13245v3#page=2) | 2 | Figure 2 | **Shared keys and values** · Count stored groups separately from query heads |
| [Shazeer 5](https://arxiv.org/pdf/1911.02150v1#page=5) | 5 | Section 3 | **Multi-query limit** · Calculate the byte count for one group |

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

# 10 · Multimodal transformers

## Ask the picture two questions

Put the slips back on the card. I write two words beside it, “top” and “bottom”. I want a brightness for each word. Which of the six objects should receive an answer?

Keep the four brightnesses in a column $V$. Give the two top patches key $+1$ and the two bottom patches key $-1$. Let “top” ask with query $q=(\log 3)/2$ and “bottom” with $-q$. These are hand-set projections of two modalities, text and image, into a common score space.

![Each word distributes three quarters of its mass to one half of the card.](structures/words.svg)

The first query gives scores $q,q,-q,-q$. Subtract the smallest and exponentiate. Since $\exp(2q)=3$, the four votes have relative sizes $3,3,1,1$. The top word returns $33/8$. Reversing the votes gives $51/8$ for the other word. Neither answer is the mean of the named half.

### Where the answer lives

Queries $Q$ have two rows. Keys $K$ and values $V$ have four. With common query and key width $d_k$ and value width $d_v$, cross-attention gives

$$
Y=\operatorname{softmax}(QK^\top/\sqrt{d_k})V .
$$

Normalize each word across its visible patches. The weights have shape $2\times4$ and the answer has shape $2\times d_v$. A mask allowing only the named half would recover 3 and 7.5. A captioning decoder can use a different query at every word while the picture stays put.

*Prince, p. 227, Fig. 12.14. Aggarwal, p. 440, Fig. 12.3. Original signed keys.*

## Whose order is it?

Exchange the two words. The two answers exchange places. Exchange two patch records instead and neither answer should move. Why do these two experiments have different outcomes?

Write $A$ for the rectangle of attention weights. Let $P$ reorder the words and $R$ reorder the patches. The new score rectangle is $P(QK^\top)R^\top$ before scaling. Carry the mask along with its scores, with at least one visible key per row. Reordering a row merely reorders the terms in its softmax denominator. So the new weights are $PAR^\top$, and

$$
(PAR^\top)(RV)=PAV .
$$

The patch permutation cancels. The word permutation survives. Here we have moved complete records, position information included. Reordering raw words before a contextual text encoder would ask a different question.

### A careless assistant

I swap just the 2 and the 9, leaving the position keys in place. The top word gains $7(3/8-1/8)=7/4$. Its answer rises from $33/8$ to $47/8$. The plain mean of the card has not changed by a hair.

- To check a program, scramble the records twice, once with the keys and once without them. Only the second test should change this read.

- To check what the text contributes, replace both queries by zero. With full visibility both answers are now $21/4$.

Suppose instead we have a drawer of photographs and need to find one that goes with a sentence. We could repeat this exchange for every photograph. Could we do most of the work before anyone brings in the sentence?

*Prince, p. 227, Fig. 12.14. Rectangular extension of Bishop and Bishop, p. 412, Eqs. 13.4-7.*

## Two captions in a drawer

File the card and its upside-down twin under “bright below” and “bright above”. A mean of $21/4$ on both index cards makes the filing system useless. We need an image encoder that preserves the distinction and a text encoder that expresses it in the same coordinates.

In CLIP, project each encoder's output to a common width and divide each nonzero row by its length. Write $U$ for the image rows and $T$ for the text rows. For a batch of paired examples in matching order, the matrix of scaled cosines is $Z=\lambda UT^\top$ with positive scale $\lambda$. Each diagonal entry has to compete twice.

![Normalize 32 and 8 above 1 and 16 across rows, then down columns.](structures/drawer.svg)

Take image rows $(1,0),(0,1)$, text rows $(1,0),(3/5,4/5)$ and $\lambda=5\log 2$. For the first image the correct caption gets $32/(32+8)=4/5$. For the first caption the correct image gets $32/(32+1)=32/33$.

### Two directions of retrieval

Let $p_i$ be the diagonal probability after row normalization of the exponentials and $q_i$ its counterpart after column normalization. With $n$ pairs, average both cross-entropies.

$$
\mathcal{L}=-\frac{1}{2n}\sum_{i=1}^n(\log p_i+\log q_i).
$$

The other two probabilities are $16/17$ and $2/3$. One normalization used twice would miss the weaker match. We can save the image rows and compare a new text row with all of them. No entry in this table says which patch justified the match.

*Radford et al., p. 5, Fig. 3. Original unit vectors and fixed scale.*

## An unseen translation

Replace both captions by “a square card”. With a deterministic text encoder the two columns coincide. No increase in scale can lift either row's designated probability above one half. The labels have made a true description into a rival. We could give credit for the total probability of all valid captions, but that would still teach us nothing about which way up the card lies.

Now keep the two distinct meanings and describe each in three languages. We have translations between A and B and between B and C. Nobody has supplied an A to C pair. Can we translate one anyway?

### A small dictionary we can check

Name the meanings by the two unit vectors $(1,0)$ and $(0,1)$. In A and B list “bright below” first. In C list it second. Encode a sentence by its local one-hot index. Use the identity for the A and B encoders and swap coordinates for C. Decode by the inverse map for the target language.

- The first A sentence has code $(1,0)$. The C decoder swaps it to $(0,1)$, selecting the second C sentence.

- For each meaning, exact agreement on both observed pairs forces agreement across the missing pair by transitivity. Reconstruction in each language keeps the two codes distinct. Agreement alone permits one constant code.

Disconnect C and we can swap its encoder and decoder together without spoiling reconstruction. The unseen translation reverses. Even a connected language graph is insufficient if the bridge omits the very distinction we need. Which pair of examples would you add to catch the reversal?

*Aggarwal, p. 304, Ex. 8.10. Radford et al., p. 5, Fig. 3. Finite dictionary, no claim of generalization.*

[Open Lab 13](../notebooks/13-multimodal.ipynb)

## Which comparison matters?

### 1. Two normalizations

A program returns two rows of four weights. Each column sums to one. Could every row also sum to one? What shape would a reverse read have with word values of width three?

### 2. A lost word

A third word has no visible patches. A programmer replaces every forbidden score by the same finite negative number. What does this word read? What if we use negative infinity instead?

### 3. A second camera

A depth camera raises the last value from 9 to 13. Hold keys fixed. Which word changes more? Compute both changes. What if depth also affects the keys?

### 4. A tempting shortcut

Compute the symmetric loss in natural units. Does duplicating the row loss in place of the column loss raise or lower the answer? Why are perfectly matched orthonormal embeddings a poor test?

### 5. Birdsong

A collection pairs bird calls with species names and names with photographs. Morning and evening calls share a name. Can we match a morning call to a morning photograph through that name? What evidence would resolve the ambiguity?

*Multimodal 01-04 and Lab 13.*

<details>
<summary>Worked solutions · Count the mass first</summary>

### 1. Two normalizations

Adding column totals gives four units of mass. Adding the proposed row totals gives two, a contradiction. For a reverse read use four patch queries, two word keys and a $2\times3$ word value array. Four vectors of width three return to the patches.

### 2. A lost word

Four equal finite scores give four quarters, returning $21/4$. At negative infinity the exponential sum is zero. Reject the row or bypass attention and return a zero vector with a separate validity bit. Zero alone could be an honest reading from a dark picture.

### 3. A second camera

The change is four times the last weight. The top answer gains $4/8=0.5$ and the bottom gains $12/8=1.5$. If the last key changes, so can the denominator. The other three patches can contribute different amounts even with unchanged values.

### 4. A tempting shortcut

The mean row loss is half the log of $(5/4)(17/16)$, about $0.142$. The column loss is half the log of $(33/32)(3/2)$, about $0.218$. Their average is about $0.180$ nats. Duplicating the row loss understates it. With identical orthonormal rows the score matrix is a multiple of the identity and both losses agree.

### 5. Birdsong

Assign the morning call to either photograph, exchanging the evening call with it. All four name links survive. A time label on both sides, or one synchronized pair under a one-to-one constraint, resolves this pair. More examples bearing only the same name cannot supply the missing distinction.

*Multimodal 01-04 and Lab 13.*

</details>

## Recall · Words beside a picture

<details>
<summary>Which objects get answers?</summary>

Two word queries read four patch values. Normalize across visible patches. Votes proportional to $(3,3,1,1)$ give the first word $33/8$.

</details>

<details>
<summary>Which permutation survives?</summary>

Move each patch key, value and mask column together. That permutation cancels. The query permutation survives.

</details>

<details>
<summary>What competes with a match?</summary>

The first pair has probability $4/5$ among captions and $32/33$ among images. Average both negative log probabilities over all pairs.

</details>

<details>
<summary>When can a bridge settle a translation?</summary>

The bridge must preserve the meaning in question. Reconstruction separates meanings. Disconnect a language and its dictionary can reverse.

</details>

[Source passages](../knowledge/multimodal.csv) · [Editions and papers](../audits/structures.md)

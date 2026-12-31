# 9 · Graph neural networks

## Cut the card apart

Cut the four slips free and join them with three pieces of string, from $a$ to $b$, $b$ to $c$ and $c$ to $d$. The 4 and the 6 used to lie diagonally across the card. Now they are neighbors. How soon can the 2 learn that the far end carries a 9?

Have each slip send its number down every string. Keep a copy at home. When all messages have arrived, replace the number by the mean of the copies on hand.

![Shading marks the expanding reach of the 9 over two rounds.](structures/strings.svg)

At $b$ we get $(2+4+6)/3=4$. A moment later the envelope from $c$ will contain $19/3$ and so will carry news of the 9. Wait one more round for the news to reach $a$. Updating in place, starting at $d$, would let the news travel three edges in one round.

### The graph supplies the mask

A graph consists of vertices and edges. Write $A_{ij}=1$ for a string between vertices $i$ and $j$ and zero otherwise. The diagonal starts at zero. Set $B=A+I$ to include the copies kept at home. Use $B$ as a visibility mask with true for one. Equal visible scores give exactly our update.

More generally each sender computes a message, the receiver combines its messages without regard to arrival order and a shared function updates its state. With only local messages and no global operation, one round extends the possible range of dependence by at most one edge.

*Bishop and Bishop, p. 415, Algorithm 13.1. Aggarwal, p. 366, Fig. 10.2. Prince, p. 250, Fig. 13.7.*

## Two ways to divide by three

Put 1 on every slip. Averaging gives 1 back everywhere. Will a graph convolution do the same?

Let $D$ be diagonal with $D_{ii}$ the row sum of $B$. Our four counts are $(2,3,3,2)$. Stacking the messages in rows of $X$, the mean is $D^{-1}BX$. The coefficient from $a$ to $b$ is $1/3$. From $b$ to $a$ it is $1/2$. We have given a direction to an undirected string.

### Share the division

Take the geometric mean of the two coefficients. Each end now contributes the reciprocal square root of its own count. A graph convolutional network can use the symmetric matrix $S$ so obtained.

$$
S=D^{-1/2}BD^{-1/2},\qquad H=\sigma(SXW).
$$

For four nodes with $f$ input features, $S$ is four by four and $W$ has $f$ rows and one column per output feature. Apply the activation $\sigma$ entry by entry. With one channel, unit weight and identity activation, the 2 becomes $1+4/\sqrt{6}$ instead of 3. Even constant ones give $1/2+1/\sqrt{6}$ at the end.

What stays fixed? Put the square roots of the counts on the slips. The right factor cancels them to ones. Multiplication by $B$ gives the counts and the left factor restores their square roots. On a regular graph all counts agree, so both normalizations coincide.

An isolated slip still counts itself. Remove that loop and its mean is undefined. An implementation must either refuse that row or specify what replaces the missing message.

*Bishop and Bishop, p. 416, Eqs. 13.12-14. Aggarwal, p. 369, Eqs. 10.4-5.*

## Move the strings too

Exchange the first and third slips, leaving the strings tied to the same places on the table. Put the answers back in alphabetical order. At $a$ I get $(4+2+9)/3=5$. I used to get 3. Did the network depend on my numbering?

We moved the 2 into the middle of the path. A renaming must leave its neighbors alone. Let $P$ permute the four rows. Then $PX$ moves the features, $PB$ moves the lists of senders and $PBP^\top$ renames the senders inside each list. This is why the adjacency matrix needs two permutations.

### Watch the middle factors disappear

The new counts are the old counts in the new order, so the new diagonal matrix is $PDP^\top$. Taking reciprocal square roots only changes the diagonal entries. Substitute these factors into the symmetric convolution and cancel each $P^\top P=I$. The new mixing matrix is $PSP^\top$. Thus

$$
\sigma((PSP^\top)(PX)W)=P\sigma(SXW).
$$

The last step uses the same activation on every row. This property is permutation equivariance. Applying the identity one layer at a time proves it for a stack. Row means obey the same argument with one inverse degree factor.

- Ask for a prediction per vertex and its row must travel with the vertex.

- Ask for one prediction per graph and average the final rows. A permutation only changes the order of the summands. This readout is invariant.

The expert queue met the same test on the slips. There the first two arrivals mattered. Here a sum has no first arrival.

*Prince, p. 246, Fig. 13.5. Bishop and Bishop, pp. 412 and 418, Eqs. 13.4-7 and 13.19.*

## Can the receiver change its mind?

The 4 now has to decide how much to trust the 2 and the 6. Can a learned attention rule prefer the 6 at one receiver and the 2 at another?

Use a graph attention network, or GAT. Transform each node by the same linear map. Split a linear score on the concatenated receiver and sender features into a receiver part $r_i$ and a sender part $s_j$. Apply a leaky rectifier $L$, with slope one above zero and slope $0.2$ below. Normalize over the visible senders of $i$.

$$
e_{ij}=L(r_i+s_j),\qquad
\alpha_{ij}=\frac{\exp(e_{ij})}{\sum_{k:B_{ik}=1}\exp(e_{ik})}.
$$

Give each positive reading $x$ two features $(\log x,x)$. Set the receiver part to zero, score by the first feature and read the second. At $b$ the three weights are proportional to $2,4,6$. The output is

$$
(2^2+4^2+6^2)/(2+4+6)=14/3 .
$$

### A limit of this particular score

Try changing the receiver term. If $s_j>s_k$, adding the same number to both preserves the inequality. So do the increasing rectifier and the exponential. Division by a common positive sum finishes the proof. Within this head two common senders can never exchange rank. Their odds can change when a score crosses zero.

A dot product behaves differently. With scalar keys 2 and 6, queries $+1$ and $-1$ give opposite rankings. And nothing in the dot product insists that the question come from a slip at all. It could come from a word.

*Prince, p. 260, Eqs. 13.23-24. Bishop and Bishop, p. 421, Eqs. 13.24-28. Original ranking test.*

[Open Lab 12](../notebooks/12-graphs.ipynb)

## What do the strings remember?

### 1. A silent neighbor

A sensor reports the mean signal from nearby transmitters. Find two neighborhoods it cannot distinguish. What feature would let it count working transmitters?

### 2. The first signal

Raise the 9 by one. With self-inclusive means, find the first round in which the 2 changes and the exact change. What would one in-place sweep from right to left report?

### 3. A relabeling test

Swap the first and third feature rows and only the corresponding rows of the mask. Restore the outputs. What does $a$ report? How could this agree with freezing the entire mask?

### 4. Two stubborn senders

Two common senders have score parts $-1$ and $1$. Compare the odds in favor of the second at receiver parts 0 and 2 with leaky slope $0.2$. Give a score that can reverse their ranking.

### 5. A molecular puzzle

Six identical atoms form either a hexagon or two disjoint triangles. Prove that shared message passing with identical initial features, no edge labels, only bonded neighbors and a sum readout cannot distinguish them. What extra measurement would help?

*Graphs 01-04 and Lab 12.*

<details>
<summary>Worked solutions · The first signal</summary>

### 1. A silent neighbor

One message of 4 and three messages of 4 both average to 4. Sum an extra constant feature equal to one. Averaging that feature would still give one.

### 2. The first signal

The only three-edge walk from $d$ to $a$ visits $c$ and $b$ in turn. The receiving counts are 3, 3 and 2, giving $1/18$. No shorter walk exists. Writing $d$ first in place halves its own change. The next three writes propagate that half in the same sweep, giving $1/36$ at $a$.

### 3. A relabeling test

The row for $a$ still selects columns one and two, now holding 6 and 4. Its mean is 5. The third selected mean is also 5, so exchanging those outputs has no effect. Raise the 9 to 12. The third mean rises to 6 while the first stays at 5. The frozen mask now returns 6 at $a$.

### 4. Two stubborn senders

Subtract the smaller score after the rectifier. The gaps are $1.2$ and 2, giving odds $\exp(1.2)$ and $\exp(2)$. Both exceed one. Multiply the sender part by a query that changes sign to reverse the order.

### 5. A molecular puzzle

Suppose all six states in both graphs equal the same vector. Every vertex receives two identical messages and gives the same update. The initial states start the induction. Both sums are six copies of the same vector. Record whether the two neighbors are joined. Only the triangles answer yes.

*Graphs 01-04 and Lab 12.*

</details>

## Recall · Retie the strings

<details>
<summary>How far does news travel?</summary>

Send the old states simultaneously. Three rounds are needed from the 9 to the 2. An isolated node needs a loop or an explicit policy.

</details>

<details>
<summary>Which vector survives?</summary>

A mean fixes ones. Symmetric normalization fixes the square roots of the counts. Each endpoint contributes one reciprocal square root.

</details>

<details>
<summary>What follows a renaming?</summary>

Move the features once and the adjacency on both axes. The sender permutation cancels. The receiver permutation survives until pooling.

</details>

<details>
<summary>Can a receiver reverse two senders?</summary>

An additive receiver term followed by an increasing rectifier preserves order within a head. A signed dot product can reverse it.

</details>

[Source passages](../knowledge/graphs.csv) · [Editions and papers](../audits/structures.md) · [Next chapter](multimodal.md)

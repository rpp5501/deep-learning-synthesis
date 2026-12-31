# 8 · Vision transformers

## Where is the bright corner?

I have pasted the four slips onto a square of card. The 2 and the 4 go across the top, the 6 and the 9 across the bottom. Close your eyes while I turn the card upside down. I will tell you the mean brightness of the card. Can you tell whether I turned it?

A camera gives us a little more to go on. In our photograph each slip occupies a square of four pixels. Cut out the top left square and read across the first row, then across the second. We get $(2,2,2,2)$. Now photograph a crease down the middle of that slip.

![A flat square and two creases with mean two. Only a vertical crease changes the column contrast.](structures/crease.svg)

All three patches have mean 2. In the middle patch the right column is two units brighter than the left. One more column of weights would have saved this crease.

### A patch becomes a token

Put the four patches in a $4\times4$ array $X$, one flattened patch per row. Form $XW$ with the following two columns of $W$.

- $(1,1,1,1)^\top/4$ gives the mean.

- $(-1,1,-1,1)^\top/2$ gives the right mean less the left.

This is a patch embedding with two features. A vision transformer learns the weights and shares them across patches. For square patches of side $p$ and $C$ channels the input width is $p^2 C$. Flattening merely reorders entries. Our projection discards information. Which two photographs will now be indistinguishable to every subsequent layer?

*Prince, p. 231, Fig. 12.17. Original two-feature camera.*

## A fifth slip

Put the uncreased patches back. A classifier must return one answer for the card. I shall give it a blank slip on which to write the answer. How can a blank slip ask a useful question?

Prepend a trainable class token to the four patch rows. Add a position vector to each row. An encoder block now acts on five rows of width two. Its attention scores per head form a $5\times5$ square. A small classifier reads the final class row. During training the classification loss can change the initial class token through every block between the blank slip and the answer.

### One head we can take apart

Strip away the other branches and look at the class query alone. Start its five scores at zero. Let the values be brightnesses with zero on the class row. Predict the answer before dividing.

$$
(0+2+4+6+9)/5=4.2 .
$$

The blank slip has taken a share. Hide its key from this query and we recover the patch mean $21/4$. Keep it hidden. Give each top patch a score of $\log 3$ and each bottom patch zero, using a position feature and a unit query. The four weights are proportional to $(3,3,1,1)$.

$$
(3\cdot2+3\cdot4+6+9)/8=33/8 .
$$

Turn the card. The same query now returns $51/8$. The position features stayed on the table while the slips moved. Without them, permuting the patch rows of a fully connected encoder with shared row maps simply permutes their outputs and leaves the class row alone. We shall prove this for a much less regular arrangement of slips.

*Prince, p. 231, Fig. 12.17. The masked read isolates one head of the classifier.*

## A seam in the picture

Put a fence between the two rows of the card. With equal scores inside each row, the top two patches both return 3 and the bottom two return 7.5. Repeat the operation a hundred times. How much of the 9 reaches the 2?

A row can mix only what it can see. Even learned scores cannot carry a message across a permanent fence if all other operations act separately on each side. Move the fence instead.

![A shifted grid joins four central pixels at 5.25 while the corners stay fixed.](structures/seams.svg)

Here we have gone back to the sixteen pixels. First average inside each square of side two. Shift the grid lines by one pixel in each direction. The four central pixels now share a window and each returns $21/4$. The top left pixel still returns 2.

### A computer likes windows of equal size

A cyclic shift packs the four corners together. An unmasked average would give the corner the same $21/4$ as the center. Mark a pair visible only if its pixels belong to the same clipped window in the middle drawing. Undo the shift after attention. This is the boundary trick in Swin. The drawing isolates it from learned scores and patch merging.

- With $N$ tokens and $m$ tokens per full window, $N/m$ windows cost $(N/m)m^2=Nm$ score entries per head, including packed but masked pairs.

- Full attention costs $N^2$. For our sixteen sites the counts are 64 and 256. Counting entries says nothing yet about elapsed time.

*Prince, p. 231, Figs. 12.17-18. Liu et al., p. 5, Fig. 4.*

## Which pixels have happened?

Suppose the camera must send the four brightnesses one at a time. The receiver wants a probability for the next brightness so that common values can have short codes. Would you give the receiver our class token?

Its answer already depends on the last slip. A receiver who has decoded only 2 and 4 cannot reproduce it. Reading across rows fixes a factorization for the random brightnesses $a,b,c,d$.

$$
p(a,b,c,d)=p(a)p(b\mid a)p(c\mid a,b)p(d\mid a,b,c).
$$

To predict all four during training, feed a start symbol followed by $a,b,c$. Permit each query to see its own input and all earlier inputs. Feed the unshifted targets with that same diagonal visible and the network can copy the answer.

### A different past

We can also carry a state along each row and down each column. Set states outside the top and left edges to zero. At row $i$, column $j$, add the current reading to half the sum of the two incoming states.

$$
h_{ij}=x_{ij}+(h_{i-1,j}+h_{i,j-1})/2 .
$$

The states are 2 and 5 across the top, 7 and 15 below. To predict the 9, use the incoming average 6 before adding 9. The 2 reaches this average twice, each time with weight $1/4$.

The 4 is already on the receiver's desk when the 6 arrives. Yet no path leads from the 4 down and left to the 6. A scan order tells us which information is available. The recurrence tells us which of it survives the journey.

*Prince, p. 230, Fig. 12.16. Aggarwal, p. 304, Ex. 8.12. Original linear state.*

## Moving a picture by moving the ruler

I want the 6 and the 9 at the top of a new card and the lower half blank. Should the translation be positive or negative?

Number columns to the right and rows downwards, starting at zero. For each output location $(u,v)$ ask where to take a sample. We want output row zero to read input row one. The sampling map is therefore $(u,v)\mapsto(u,v+1)$. Its two affine rows are $(1,0,0)$ and $(0,1,1)$ acting on $(u,v,1)^\top$. Fill missing pixels with zero. The picture moves up.

### What may the network move?

A spatial transformer predicts sampling coordinates from the image. To allow only rotations, measure both sets of coordinates from the center and let the network predict one angle $\theta$. Use the following two rows for $R$.

$$
(\cos\theta,-\sin\theta),\qquad(\sin\theta,\cos\theta).
$$

They have unit length and zero inner product. The determinant is $+1$, which rules out a mirror. To allow uniform zoom and translation, sample at $sRz+t$ for a centered output column $z$, a two-vector $t$ and $s=\exp(r)$. Every distance between sampling points scales by $s$ and the determinant is $s^2$. A larger sampling step makes objects look smaller.

Move the ruler down by just half a row. Linear interpolation reads $(2+6)/2=4$ at the top left and $(6+0)/2=3$ below it. Bilinear sampling repeats this weighted average along both axes. Clamping to the last row would have given 6 below. The blank margin was part of the model.

*Aggarwal, pp. 441-442, Fig. 12.4 and p. 485, Exs. 12.8-9. Pixel coordinates.*

## A dimmer with a memory

The new top row contains the old bottom row exactly. Can erasing the 2 and the 4 nevertheless change how brightly the 9 shines?

Let one channel measure brightness and another measure the crease. Squeeze each channel to its spatial mean. An excitation network takes the two means together and returns one sigmoid gate per channel. Multiply every site in a channel by its gate. This is the channel selection used in a squeeze-and-excitation block.

### The experiment

Keep the sampling map fixed. With no creases, choose the brightness gate to be $g(m)=1/(1+\exp(5-m))$, where $m$ is mean brightness. Use one hidden rectifier on the positive mean and an output bias of minus five.

- Gate first. The mean is $21/4$. The sampler moves a brightness of $9g(5.25)$, about $5.06$, into the upper right.

- Sample first. The new mean includes the two zeros and is $15/4$. The upper right becomes $9g(3.75)$, about $2.00$.

A fixed scalar commutes with a fixed linear sampler. Write $S$ for that sampler and $X$ for one channel. Pulling a scalar out of every weighted sum gives $S(gX)=gS(X)$. Our two scalars differ because the dimmer measured two different pictures. Freeze the original gate and the discrepancy vanishes.

Even the patches that leave the frame can affect those that remain. Draw a line between two slips whenever one can affect the other's answer. What shape have we drawn?

*Aggarwal, pp. 338-339, Fig. 9.12 and p. 485, Ex. 12.12. Lab 11 holds the grid fixed.*

[Open Lab 11](../notebooks/11-vision.ipynb)

## What disappeared?

### 1. A hidden crease

Find nonnegative pixels with mean 2 and zero left-right contrast whose top and bottom rows differ. Can a deeper classifier recover the distinction from this token alone?

### 2. A corner witness

A colleague rolls the sixteen pixels by one site along both axes, averages in squares of side two and rolls back. The central answers are correct. Devise a test with just one nonzero pixel to expose a missing mask.

### 3. A leak

A programmer hides the diagonal while feeding unshifted targets. Find a route from the current target to its prediction even when no attention weight uses its key.

### 4. The edge of the frame

Read half a row below each location. Compute the new mean with zero padding and with replication. Would a permutation of all four pixels affect the mean gate?

### 5. A new instrument

A microscope must preserve angles and handedness but may change magnification. A network predicts rows $(2,1)$ and $(0,2)$. The determinant is positive. Is the instrument safe? Give a test that would suffice.

*Vision 01-06 and Lab 11.*

<details>
<summary>Worked solutions · A single bright pixel</summary>

### 1. A hidden crease

Use $(1,1,3,3)$. Each column sums to 4, as on the flat slip. Both cards give the same projected array if we leave the other patches and positions alone. A deterministic function takes equal inputs to equal outputs. Add a top-bottom difference before discarding the pixels.

### 2. A corner witness

Light only the bottom right pixel to intensity 1. The top left should stay dark. With wraparound it shares a square with the light and returns $1/4$. The central four belong to the same window either way.

### 3. A leak

The residual adds the input embedding straight back to its row. Even the query can depend on the target. Shift the inputs and include a fixed start symbol. Changing a target must leave its own logits and all earlier ones unchanged.

### 4. The edge of the frame

The upper pair is $(4,6.5)$. With zeros below the image the lower pair is $(3,4.5)$, giving $18/4=4.5$. With replication it is $(6,9)$, giving $25.5/4=6.375$. A permutation preserves the sum and count, hence the gate.

### 5. A new instrument

The columns have dot product 2. Perpendicular axes would become oblique. Require orthogonal columns of equal positive length and positive determinant. The first normalized column fixes an angle. The second must be its positive quarter turn. This gives precisely a rotation times a positive scalar.

*Vision 01-06 and Lab 11.*

</details>

## Recall · Rebuild the camera

<details>
<summary>Which crease survives?</summary>

Keep the mean and half the dot product with $(-1,1,-1,1)$. This keeps a left-right difference and misses a top-bottom one.

</details>

<details>
<summary>Who took the missing share?</summary>

Five equal scores give the class token one fifth. Hide its key and the mean returns to $21/4$.

</details>

<details>
<summary>Why move the fence?</summary>

Shifted windows connect the center. Mask artificial wraparound so the top left remains 2.

</details>

<details>
<summary>Can the 4 reach the 6?</summary>

Yes in raster order. No along rightward and downward edges alone. Predict before adding the current pixel.

</details>

<details>
<summary>Which direction lifts the picture?</summary>

Sample one row lower and fill missing sites with zeros. A positive scale times a rotation preserves handedness.

</details>

<details>
<summary>When does a gate commute with sampling?</summary>

A fixed gain passes through a linear sampler. Recomputing it after cropping can change its input mean from 5.25 to 3.75.

</details>

[Source passages](../knowledge/vision.csv) · [Editions and papers](../audits/structures.md) · [Next chapter](graphs.md)

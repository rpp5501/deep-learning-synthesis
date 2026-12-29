import pytest
import torch
from torch.nn import functional as F

from scripts.run_lab import run
from scripts.tiled import tiled


def sample(n=5, m=7):
    rng = torch.Generator().manual_seed(73)
    return [torch.randn(shape, generator=rng, dtype=torch.float64, requires_grad=True)
            for shape in ((n, 4), (m, 4), (m, 3))]


@pytest.mark.parametrize("sizes", [(1, 1), (2, 3), (8, 11), (3, 2)])
@pytest.mark.parametrize("prefix", [None, 2])
@pytest.mark.parametrize("pad", [False, True])
def test_tiled_rectangular(sizes, prefix, pad):
    q, k, v = inputs = sample()
    mask = torch.ones(5, 7, dtype=torch.bool)
    if pad:
        mask[0, :2] = False
        mask[2, :4] = False
        mask[-1, 2:6] = False
    support = mask if prefix is None else mask.tril(prefix)
    y = tiled(*inputs, mask if pad else None, prefix=prefix, rows=sizes[0], cols=sizes[1])
    ref = F.scaled_dot_product_attention(q[None], k[None], v[None], attn_mask=support)[0]
    torch.testing.assert_close(y, ref)
    seed = torch.linspace(-1, 1, y.numel(), dtype=y.dtype).reshape_as(y)
    torch.testing.assert_close(torch.autograd.grad(y, inputs, seed),
                               torch.autograd.grad(ref, inputs, seed))


def test_ties_large_scores_and_empty_tiles():
    q = torch.tensor([[1000.], [-1000.], [0.]], requires_grad=True)
    k = torch.tensor([[1.], [1.], [-1.], [-1.]], requires_grad=True)
    v = torch.arange(4.).reshape(4, 1).requires_grad_()
    mask = torch.tensor([[1, 1, 0, 0], [0, 0, 1, 1], [1, 0, 0, 1]], dtype=torch.bool)
    y = tiled(q, k, v, mask, rows=2, cols=1)
    torch.testing.assert_close(y.flatten(), torch.tensor([.5, 2.5, 1.5]))
    y.sum().backward()
    assert all(t.grad.isfinite().all() for t in (q, k, v))


@pytest.mark.parametrize("cols", [1, 2])
def test_unrepresentable_numerator(cols):
    q = torch.zeros(1, 1, dtype=torch.float32)
    k = q.repeat(2, 1)
    v = torch.full_like(k, 2e38)
    # Each term and the exact mean fit. The unnormalized sum does not.
    with pytest.raises(ValueError, match="nonfinite weighted sum"):
        tiled(q, k, v, cols=cols)


def test_gradient_numerically():
    assert torch.autograd.gradcheck(lambda *args: tiled(*args, rows=1, cols=2), sample(2, 3))


def test_no_saved_pair_matrix():
    seen = []

    def save(t):
        seen.append(t.shape)
        return t

    with torch.autograd.graph.saved_tensors_hooks(save, lambda t: t):
        tiled(*sample(), prefix=2, rows=2, cols=3).sum().backward()
    assert (5, 7) not in seen
    assert seen.count((5, 1)) == 2


@pytest.mark.parametrize("kwargs", [
    dict(rows=0), dict(cols=1.5), dict(prefix=1), dict(allowed=torch.ones(5, 7)),
    dict(allowed=torch.zeros(5, 7, dtype=torch.bool)),
    dict(allowed=torch.ones(5, 7, dtype=torch.bool).triu(3), prefix=2),
])
def test_invalid(kwargs):
    with pytest.raises(ValueError):
        tiled(*sample(), **kwargs)


def test_lab_transfer():
    run("05-tiles.ipynb")

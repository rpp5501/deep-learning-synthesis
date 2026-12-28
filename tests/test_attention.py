import pytest
import torch
from torch.nn import functional as F

from scripts.attention import column_head, example, head, trajectory
from scripts.run_lab import run


torch.set_num_threads(1)
close = torch.testing.assert_close


def test_hand_calculation_and_wrong_axis():
    q, k, v = example()
    a, y = head(q, k, v)
    close(a, q.new_tensor([[.4,.2,.4], [.2,.4,.4], [.25,.25,.5]]))
    close(y[:, 0], q.new_tensor([4., 4.4, 4.5]))
    close(column_head(q.T, k.T, v.T), y.T)
    wrong = v.T @ (k @ q.T / 2**.5).softmax(1)
    assert not torch.allclose(wrong.T, y)


@pytest.mark.parametrize("masked", [False, True])
def test_unequal_lengths_and_gradients(masked):
    g = torch.Generator().manual_seed(7)
    q, k, v = inputs = [torch.randn(s, generator=g, dtype=torch.float64, requires_grad=True)
                         for s in ((2, 4), (5, 4), (5, 3))]
    mask = torch.ones(2, 5, dtype=torch.bool).tril() if masked else None
    a, y = head(q, k, v, mask)
    ref = F.scaled_dot_product_attention(q[None,None], k[None,None], v[None,None],
                                         attn_mask=mask)[0,0]
    close(a.sum(1), torch.ones_like(a[:,0]))
    close(y, ref)
    if not masked:
        close(column_head(q.T, k.T, v.T), y.T)
    close(torch.autograd.grad(y.square().sum(), inputs),
          torch.autograd.grad(ref.square().sum(), inputs))


def test_causality_and_permutation():
    q, k, v = example()
    m = torch.ones(3, 3, dtype=torch.bool).tril()
    _, y = head(q, k, v, m)
    close(y[:, 0], q.new_tensor([2., 10/3, 4.5]))
    v2 = v.clone()
    v2[2] = -50.
    close(head(q, k, v2, m)[1][:2], y[:2])
    p = [2, 1, 0]
    args = (q[p], k[p], v[p])
    close(head(*args)[1], head(q, k, v)[1][p])
    close(head(*args, m[p][:,p])[1], y[p])
    assert not torch.allclose(head(*args, m)[1], y[p])


def test_invalid_inputs():
    q, k, v = example()
    for mask in [torch.zeros(3, 3, dtype=torch.bool), torch.ones(3, 3), torch.eye(2).bool()]:
        with pytest.raises(ValueError):
            head(q, k, v, mask)
    for args in [(q, k, v[:-1]), (q, k[:, :1], v), (q[:0], k, v)]:
        with pytest.raises(ValueError):
            head(*args)


def test_printed_denominator_and_nonuniform_reference():
    q, k, v = example()
    e = (q @ k.T / 2**.5).exp()
    literal = e / (e.shape[1] * e)
    close(literal @ v, torch.full_like(v, 4.))
    assert not torch.allclose(literal, head(q, k, v)[0])


def test_euler_exact_uniform_case():
    # Equal tokens stay equal. Their common state grows by 1 + h at each step.
    x = torch.ones((3, 2), dtype=torch.float64)
    close(trajectory(x, 8)[-1], (1 + 1/8)**8 * x)


def test_lab_matches_lesson():
    lab = run()
    close(lab["Y"], head(*example())[1])


@pytest.mark.parametrize("masked", [False, True])
def test_affine_bias_gradients(masked):
    q, k, v = example()
    q = q[:2]
    mask = torch.tensor([[True, True, False], [False, True, True]]) if masked else None
    biases = tuple(q.new_tensor(b, requires_grad=True) for b in ([1., 0.], [.5, -2.], [1.]))
    bq, bk, bv = biases
    a, y = head(q+bq, k+bk, v+bv, mask)
    base, read = head(q+bq, k, v, mask)
    close(a, base)
    close(y, read+1)
    if not masked:
        close(a, q.new_tensor([[4., 1., 4.], [2., 2., 4.]]) / q.new_tensor([[9.], [8.]]))
        close(read[:, 0], q.new_tensor([4., 4.5]))
        close((a @ v.new_tensor([[2.], [4.], [9.]]))[0, 0], q.new_tensor(16/3))
    ref = F.scaled_dot_product_attention(q+bq, k+bk, v+bv, attn_mask=mask)
    close(y, ref)
    probe = y.new_tensor([[2.], [-1.]])
    got = torch.autograd.grad(y, biases, probe)
    close(got, torch.autograd.grad(ref, biases, probe))
    close(got[1], torch.zeros_like(bk))
    close(got[2], probe.sum(0))

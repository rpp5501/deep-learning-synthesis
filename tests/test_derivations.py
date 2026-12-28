"""Checks of numerical examples. The general arguments are in the manuscript."""
from math import e, log

import pytest
import torch

from scripts.attention import example, head, trajectory
from scripts.tiled import tiled

close = torch.testing.assert_close


def test_independent_permutations_and_wrong_pairing():
    q, k, v = example()
    q = q[:2]
    p, r = [1, 0], [2, 1, 0]
    support = torch.tensor([[1, 0, 1], [1, 1, 0]], dtype=torch.bool)
    _, y = head(q, k, v, support)
    _, permuted = head(q[p], k[r], v[r], support[p][:, r])
    close(permuted, y[p])
    close(head(q, k, v[r])[1].flatten(), q.new_tensor([4., 3.6]))


def test_change_basis_and_covariance():
    q, k, v = example()
    r = q.new_tensor([[2., .5], [0., 1.]])
    close(head(q @ r, torch.linalg.solve(r, k.T).T, v), head(q, k, v))
    # Enumerate a finite product distribution with correlated coordinates.
    samples = q.new_tensor([[1., 1.], [1., -1.], [-1., 1.], [-1., -1.]])
    a, b = samples @ r, samples @ r.T
    cov_a, cov_b = a.T @ a / 4, b.T @ b / 4
    close((a @ b.T).square().mean(), torch.trace(cov_a @ cov_b))


def test_euler_common_trajectory():
    x = torch.ones(3, 2, dtype=torch.float64)
    errors = []
    for n in (8, 16, 32):
        y = trajectory(x, n)[-1]
        close(y, (1+1/n)**n*x)
        errors.append(e-y[0, 0].item())
    assert errors[0] > errors[1] > errors[2] > 0


def test_preference_reversal():
    x = torch.tensor([-1., 0., 1.], dtype=torch.float64)
    delta = x[:, None] - x[[0, 2]]
    scores = torch.tanh(delta+1) - torch.tanh(delta-1)
    reads = scores.softmax(1) @ x.new_tensor([2., 6.])
    close(reads, x.new_tensor([2.86, 4., 5.14]), atol=.005, rtol=0)


def test_delayed_assessment():
    # Mask combines the two independent conditions from questions 2 and 3.
    permitted = torch.ones(2, 5, dtype=torch.bool).tril(3)
    permitted[:, 1] = False
    s = torch.zeros(2, 5, dtype=torch.float64, requires_grad=True)
    v = s.new_tensor([[0, 1], [8, 8], [2, 1], [4, 4], [6, 2]], requires_grad=True)
    y = s.masked_fill(~permitted, -torch.inf).softmax(1) @ v
    close(y, s.new_tensor([[2, 2], [3, 2]]))
    ds, dv = torch.autograd.grad(y[0, 1], (s, v))
    close(ds[0], s.new_tensor([-1, 0, -1, 2, 0])/3)
    close(dv[:, 1], permitted[0].double()/3)
    close(dv[:, 0], s.new_zeros(5))
    # Question 5 tests a later maximum and an uneven last tile.
    y = tiled(s.new_ones(1, 1), s.new_tensor([[1000], [1000], [1000+log(4)]]),
              s.new_tensor([[1], [9], [3]]), cols=2)
    assert y.item() == pytest.approx(11/3)


@pytest.mark.parametrize("values, warm, cold, slope", [
    ([2., 4., 6.], 4., 4., 0.),
    ([2., 4., 9.], 26/5, 16/3, 4*log(2)/125),
    ([2., 7., 6.], 23/5, 13/3, None),
])
def test_log_temperature(values, warm, cold, slope):
    q, k, _ = example()
    column = q.new_tensor(values)[:, None]

    def read(theta):
        weights, result = head(q[:1] / theta.exp(), k, column)
        assert weights.shape == (1, 3) and result.shape == (1, 1)
        return result.squeeze()

    theta = q.new_zeros((), requires_grad=True)
    close(read(theta), q.new_tensor(warm))
    close(read(theta - log(2)), q.new_tensor(cold))
    if slope is not None:
        def loss(t):
            return (read(t) - 16/3).square()/2

        actual, = torch.autograd.grad(loss(theta), theta)
        close(actual, q.new_tensor(slope), atol=1e-14, rtol=1e-12)
        step = 1e-5
        difference = (loss(theta+step) - loss(theta-step))/(2*step)
        close(actual, difference, atol=1e-9, rtol=0.)


def test_weight_boundary_requires_single_visible_key():
    q, k, v = example()
    p, _ = head(q[:1], k, v)
    assert ((0 < p) & (p < 1)).all()
    p, y = head(q[:1], k, v, torch.tensor([[False, True, False]]))
    close(p, q.new_tensor([[0., 1., 0.]]))
    close(y, v[1:2])

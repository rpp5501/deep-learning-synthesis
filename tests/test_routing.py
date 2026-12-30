"""Check actual expert calls, row identities and score derivatives separately."""
from itertools import permutations

import pytest
import torch

from scripts.routing import TwoExperts, dense_reference
from scripts.run_lab import run


def rows(*xs):
    return torch.tensor(xs, dtype=torch.float64).reshape(-1, 1)


@pytest.fixture
def model():
    return TwoExperts()


@pytest.mark.parametrize("capacity,retry", [(None, False), (2, False), (2, True), (1, True)])
@pytest.mark.parametrize("weighted", [False, True])
def test_all_orders(model, capacity, retry, weighted):
    x = rows(2, 4, 6, 9)
    for order in permutations(range(4)):
        ids = torch.tensor(order)
        batch = x[ids]
        opts = dict(retry=retry, weighted=weighted)
        out = model(batch, capacity, **opts)
        expected = dense_reference(batch[:, 0].tolist(), capacity, **opts)
        torch.testing.assert_close(out.output, rows(*expected), atol=1e-12, rtol=0)
        stable = model(batch, capacity, priority=ids, **opts)
        torch.testing.assert_close(stable.output[ids.argsort()], model(x, capacity, **opts).output)


def test_real_calls_and_ties(model):
    seen = []
    for e, expert in enumerate(model.experts):
        expert.register_forward_hook(lambda mod, args, out, e=e: seen.append((e, len(out))))
    assert sum(p.numel() for p in model.parameters()) == 8
    r = model(rows(7, 1, 0, -3))
    assert r.requested.tolist() == [4, 0] and r.accepted.tolist() == [2, 0]
    assert seen == [(0, 2)]
    x = rows(2, 4, 6, 9).requires_grad_()
    y = model(x).output
    assert seen[1:] == [(0, 2), (1, 1)]
    assert torch.autograd.grad(y[2], x)[0].flatten().tolist() == [0, 0, 1, 0]


def test_padding_and_empty(model):
    x = rows(2, 4, 6, 9)
    r = model(x, valid=torch.tensor([False, True, True, True]))
    assert r.served.tolist() == [-1, 0, 0, 1]
    assert r.balance == model(x[1:]).balance
    for batch in (x, rows()):
        y = model(batch, valid=torch.zeros(len(batch), dtype=torch.bool))
        assert y.balance == 0 and torch.equal(batch, y.output)
    assert torch.equal(model(x, 0, retry=True).output, x)
    with pytest.raises(ValueError):
        model(x, -1)
    with pytest.raises(ValueError):
        model(x, priority=torch.zeros(4))


def test_priority_and_prefix(model):
    # c and b fit in the prefix. The late a can evict c only with global ranking.
    x = rows(6, 4, 2)
    assert model(x).output[0] == model(x[:2]).output[0] == 12
    assert model(x, priority=x[:, 0]).output[0] == 6
    assert model(x[:2], priority=x[:2, 0]).output[0] == 12
    assert model(rows(6, 4, 2, 9), 1, retry=True).served.tolist() == [0,-1,-1,1]


@pytest.mark.parametrize("what", ["unit", "balance", "gate", "retry"])
def test_router_gradient(model, what):
    x = rows(2, 4, 6, 9).requires_grad_()
    def value():
        r = model(x, None if what != "retry" else 2, weighted=what != "unit",
                  retry=what == "retry")
        return r.balance if what == "balance" else r.output[2, 0]
    grad = torch.autograd.grad(value(), model.router.bias, allow_unused=True)[0]
    h = 1e-5
    with torch.no_grad():
        model.router.bias[0] += h
        plus = value()
        model.router.bias[0] -= 2*h
        numerical = (plus - value()) / (2*h)
    if what == "unit":
        assert grad is None and numerical == 0
    else:
        assert abs(grad[0] - numerical) < 1e-8
        assert (grad[0] < 0) == (what == "retry")


def test_lab():
    scope = run("10-routing.ipynb")
    assert scope["hard_grad"] < 0 < scope["soft_grad"]
    assert scope["counter"] == pytest.approx(.885)

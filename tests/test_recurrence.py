"""Independent checks for the CPU recurrence lab."""
import pytest
import torch

from scripts.run_lab import run


@pytest.fixture(scope="module")
def lab():
    return run("02-recurrence.ipynb")


@pytest.mark.parametrize("coefficient", [-0.75, 0., 0.5, 1., 2.])
def test_unrolled_input_derivatives(lab, coefficient):
    x = torch.tensor([2., 3., 4., 1., -2.], dtype=torch.float64, requires_grad=True)
    states = lab["encode"](x, coefficient)
    # The last state is a linear functional of every input.
    weights = x.new_tensor([coefficient**k for k in reversed(range(len(x)))])
    torch.testing.assert_close(states[-1], x @ weights)
    torch.testing.assert_close(torch.autograd.grad(states[-1], x)[0], weights)


def test_local_loss_contribution(lab):
    x = lab["u"]
    a = x.new_tensor(.5, requires_grad=True)
    h = lab["encode"](x, a)
    loss = ((h[1] - 3)**2 + (h[2] - 5)**2) / 2
    torch.testing.assert_close(torch.autograd.grad(loss, a)[0], x.new_tensor(7.))


def test_attention_derivatives_and_collision(lab):
    x = lab["u"]
    close = torch.testing.assert_close
    close(lab["du"], x.new_tensor([.6, .4, .4]))
    close(lab["ds"], x.new_tensor([-.8, 0., .8]))
    close(lab["V2"][-1], lab["V"][-1])
    close(lab["A"] @ (lab["V2"] - lab["V"]), x.new_tensor([[.8], [.4]]))
    # Symmetric weights mask the change for one message only.
    first, second = lab["additive"]
    close(first @ lab["V"], second @ lab["V"])
    assert not torch.allclose(first @ lab["V2"], second @ lab["V2"])

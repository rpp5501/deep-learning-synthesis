"""Regression checks for the two-head lesson and its standalone notebook."""
import math

import pytest
import torch
from torch.nn import functional as F

from scripts.run_lab import run


close = torch.testing.assert_close


@pytest.fixture(scope="module")
def lab():
    return run("03-blocks.ipynb")


def test_two_heads_and_read_perturbation(lab):
    x, weights, reads = lab["X"], lab["A"], lab["Y"]
    assert weights.shape == (2, 3, 3)
    assert reads.shape == (2, 3, 1)
    close(weights[0], x.new_tensor([[.4, .2, .4], [.2, .4, .4], [.25, .25, .5]]))
    close(weights[1], x.new_full((3, 3), 1 / 3))
    close(reads[..., 0], x.new_tensor([[4., 4.4, 4.5], [4., 4., 4.]]))
    changed = weights @ x.new_tensor([[2.], [4.], [9.]])
    delta = lab["project"](changed) - lab["M"]
    close(delta[0], x.new_tensor([.2, 2.2]))
    close(delta[:, 1] - delta[:, 0], x.new_full((3,), 2.))


def test_concatenation_for_unequal_widths(lab):
    x = lab["X"]
    y = torch.arange(30, dtype=x.dtype).reshape(3, 5, 2)
    w = torch.arange(48, dtype=x.dtype).reshape(6, 8)
    result = lab["project"](y, w)
    assert result.shape == (5, 8)
    close(result, sum(head @ part for head, part in zip(y, w.split(2))))


def reference(x, pre):
    """Independent path using built-in normalization and scaled attention."""
    def norm(z):
        return F.layer_norm(z, (2,), eps=.25)

    def mix(z):
        k = z * (math.sqrt(2) * math.log(2))
        v = 2 * z[:, :1] + 4 * z[:, 1:]
        selective = F.scaled_dot_product_attention(z[None], k[None], v[None])[0]
        uniform = v.mean(dim=0)
        return torch.cat((selective - uniform, selective + uniform), dim=-1)

    def ff(z):
        return torch.stack((3 * z[:, 1].relu(), torch.zeros_like(z[:, 0])), dim=1)

    if pre:
        z = x + mix(norm(x))
        return z + ff(norm(z))
    z = norm(x + mix(x))
    return norm(z + ff(z))


@pytest.mark.parametrize("pre", [True, False])
def test_block_forward_gradients_and_order(lab, pre):
    # Include a fourth row to catch code specialized to the three-token example.
    x = lab["X"].new_tensor([[2., .3], [-1., 4.], [2., 1.], [0., -3.]], requires_grad=True)
    actual = lab["block"](x, pre=pre)
    expected = reference(x, pre)
    close(actual, expected)
    cotangent = x.new_tensor([[.2, 1.], [1., -1.], [.5, 2.], [3., 1.]])
    close(torch.autograd.grad(actual, x, cotangent), torch.autograd.grad(expected, x, cotangent))
    perm = [3, 0, 2, 1]
    close(lab["block"](x[perm], pre=pre), actual[perm])


def test_constant_rows_and_independent_token_shifts(lab):
    x, block, norm = lab["X"], lab["block"], lab["norm"]
    close(norm(x)[2], x.new_zeros(2))
    shifts = x.new_tensor([[1.5], [-3.], [4.]]).expand_as(x)
    out = block(x + shifts, pre=True)
    close(out - lab["pre_out"], shifts)
    close(norm(out), norm(lab["pre_out"]))
    assert not torch.allclose(block(x + shifts, pre=False), lab["post_out"] + shifts)


def test_residual_jacobian_with_and_without_final_norm(lab):
    zero = lab["X"].new_zeros(2)
    close(lab["jac"], zero.new_full((2, 2), .5))
    composite = torch.autograd.functional.jacobian(lambda x: lab["norm"](lab["step"](x)), zero)
    close(composite, zero.new_zeros(2, 2))


def test_deletion_depends_on_observation_point(lab):
    x, ablate, block = lab["X"], lab["ablate"], lab["block"]
    assert lab["Y"][0].abs().min() > 0
    close(ablate(x, 0), block(x, pre=False))
    assert not torch.allclose(ablate(x, 1), block(x, pre=False))
    close(ablate(x, 1, True), block(x, pre=True))
    changed = x.new_tensor([[2., -1.], [3., 1.], [.1, .3], [.7, -.8]])
    close(ablate(changed, 0), block(changed, pre=False))
    assert not torch.allclose(ablate(changed, 1, True), block(changed, pre=True))

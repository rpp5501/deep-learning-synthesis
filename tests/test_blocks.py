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


def test_independent_heads_and_post_ln(lab):
    x, trace = lab["X"], lab["trace"]
    close(trace["weights"][1], x.new_tensor([[.2, .4, .4], [4/9, 1/9, 4/9],
                                             [4/14, 2/14, 8/14]]))
    close(trace["joined"], x.new_tensor([[4., 3.], [4.4, 23/9], [4.5, 42/14]]))
    close(trace["first"][0], x.new_tensor([2., 7.]))
    t = 5 / math.sqrt(26)
    close(trace["normalized"][0], x.new_tensor([-t, t]))
    close(trace["second"][0], x.new_tensor([2*t, t]))
    close(trace["output"][0], x.new_tensor([5., -5.]) / math.sqrt(51))
    shared = lab["tied"](lab["ids"])
    close(shared["output"][0], trace["output"][0])
    assert not torch.allclose(shared["output"][1], trace["output"][1])


def test_single_frozen_head_with_shared_value_map(lab):
    x, weights, values = lab["X"], lab["single_weights"], lab["single_value"]
    n, width = x.shape
    transform = lab["single_assembled"]
    assert transform.shape == (n * width, n * width)
    close(values, x.new_tensor([[2., 1.], [4., 3.]]))
    for j in range(n):
        for i in range(n):
            block = transform[j * width:(j + 1) * width, i * width:(i + 1) * width]
            close(block, weights[i, j] * values)
    close(lab["single_reads"][0], x.new_tensor([4., 13/5]))


def test_frozen_residual_blocks(lab):
    model, x, trace = lab["tiny"], lab["X"], lab["trace"]
    blocks = lab["residual_blocks"]
    assert blocks.shape == (3, 3, 2, 2)
    close(blocks[0, 0], x.new_tensor([[8., 5.], [5., 16.]]) / 5)
    close(blocks[1, 0], x.new_tensor([[0., 4.], [-2., 10.]]) / 5)
    close(torch.einsum("jd,jide->ie", x, blocks), trace["first"])
    close(lab["frozen_twice"], 2 * trace["first"])

    doubled = lab["doubled_trace"]
    relative = trace["weights"].pow(4)
    close(doubled["weights"], relative / relative.sum(dim=-1, keepdim=True))
    close(lab["recomputed_twice"][0] - lab["frozen_twice"][0],
          x.new_tensor([-28., 28.]) / 33)
    assert not torch.allclose(model.l1(2 * trace["first"]), 2 * trace["normalized"])


def test_shared_parameters_and_length(lab):
    sensor, ids = lab["sensor"], lab["ids"]
    assert sensor.k1 is sensor.k2
    assert lab["copied"].k1 is not lab["copied"].k2
    assert lab["counts"] == [49, 49, 45, 43, 55]
    assert sensor(ids.repeat(2))["weights"].shape == (2, 6, 6)
    assert lab["count"](sensor) == 55
    model = lab["tiny"]
    model(ids)["output"][:, 0].sum().backward()
    assert all(p.grad is not None and p.grad.isfinite().all() for p in model.parameters())


def test_encoder_and_tied_pretraining_budget(lab):
    encoder = lab["bert_encoder"]
    blocks = encoder["blocks"]
    attention = blocks[0]["projections"][0]
    assert len(blocks) == 24
    assert (attention.num_heads, attention.head_dim) == (16, 64)
    assert all(p.is_meta for p in lab["pretrained"].parameters())
    assert lab["bert_budget"] == {
        "word_embeddings": 30_720_000,
        "block_matrices": 301_989_888,
        "block_biases": 221_184,
        "block_norms": 98_304,
        "position_embeddings": 524_288,
        "type_embeddings": 2_048,
        "embedding_norm": 2_048,
    }
    assert lab["encoder_count"] == 333_557_760
    assert lab["pooler_count"] == 1_049_600
    assert lab["longer_encoder_count"] == 334_082_048
    assert lab["pretraining_count"] == 1_083_698
    assert lab["pretrained_count"] == 335_691_058
    assert lab["decoder"].weight is encoder["word_embeddings"].weight

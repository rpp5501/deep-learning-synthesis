from math import log

import pytest
import torch
from torch.nn import functional as F

from scripts.compression import (
    causal_feature_attention_explicit,
    causal_linear_attention,
    latent_kv_absorbed,
    latent_kv_expanded,
    taylor_positive_features,
)

DTYPE = torch.float64


@pytest.mark.parametrize("prefix", [None, 0, 2])
def test_latent_reads_and_gradients(prefix):
    rng = torch.Generator().manual_seed(17)
    rows = 3
    records = 5 if prefix is None else prefix + rows
    q, latent, key_up, value_up = inputs = tuple(
        torch.randn(shape, generator=rng, dtype=DTYPE, requires_grad=True)
        for shape in ((2, rows, 4), (records, 2), (2, 2, 4), (2, 2, 3))
    )
    allowed = None if prefix is None else torch.ones(rows, records, dtype=torch.bool).tril(prefix)
    reference = F.scaled_dot_product_attention(
        q, latent @ key_up, latent @ value_up, attn_mask=allowed
    )
    cotangent = torch.linspace(-1, 1, reference.numel(), dtype=DTYPE).reshape_as(reference)
    expected_grad = torch.autograd.grad(reference, inputs, cotangent)

    for read in (latent_kv_absorbed, latent_kv_expanded):
        actual = read(*inputs, prefix=prefix)
        torch.testing.assert_close(actual, reference, atol=1e-12, rtol=1e-12)
        torch.testing.assert_close(
            torch.autograd.grad(actual, inputs, cotangent), expected_grad, atol=1e-12, rtol=1e-12
        )


def test_latent_value_edit_preserves_scores_and_reveals_different_head_weights():
    q = torch.tensor([[[1.0]], [[-1.0]]], dtype=DTYPE)
    latent = torch.tensor([[0, 2], [log(2), 4], [log(4), 6]], dtype=DTYPE)
    key_up = latent.new_tensor([[[1], [0]]]).expand(2, -1, -1)
    value_up = latent.new_tensor([[[0], [1]]]).expand(2, -1, -1)
    edited = latent.clone()
    edited[-1, 1] = 9

    for read in (latent_kv_absorbed, latent_kv_expanded):
        original = read(q, latent, key_up, value_up).flatten()
        changed = read(q, edited, key_up, value_up).flatten()
        torch.testing.assert_close(original, latent.new_tensor([34 / 7, 22 / 7]))
        torch.testing.assert_close(changed - original, latent.new_tensor([12 / 7, 3 / 7]))


def test_latent_one_visible_row_and_invalid_prefix():
    q = torch.tensor([[[6.0, -2.0]]], dtype=DTYPE)
    latent = q.new_tensor([[4.0]])
    key_up = q.new_zeros((1, 1, 2))
    value_up = q.new_tensor([[[2.0, -1.0]]])
    for read in (latent_kv_absorbed, latent_kv_expanded):
        torch.testing.assert_close(read(q, latent, key_up, value_up, prefix=0),
                                   q.new_tensor([[[8.0, -4.0]]]))
        with pytest.raises(ValueError, match="M = prefix"):
            read(q, latent, key_up, value_up, prefix=1)
        with pytest.raises(ValueError, match="incompatible latent"):
            read(q, latent, key_up[..., :1], value_up)


def test_feature_prefix_reads_and_gradients():
    rng = torch.Generator().manual_seed(19)
    q_features, k_features = (
        torch.rand(5, 3, generator=rng, dtype=DTYPE, requires_grad=True) for _ in range(2)
    )
    v = torch.randn(5, 2, generator=rng, dtype=DTYPE, requires_grad=True)
    inputs = (q_features, k_features, v)
    prefix = causal_linear_attention(*inputs)
    explicit = causal_feature_attention_explicit(*inputs)
    cotangent = torch.linspace(-1, 1, prefix.numel(), dtype=DTYPE).reshape_as(prefix)
    torch.testing.assert_close(prefix, explicit, atol=1e-12, rtol=1e-12)
    torch.testing.assert_close(
        torch.autograd.grad(prefix, inputs, cotangent),
        torch.autograd.grad(explicit, inputs, cotangent),
        atol=1e-12,
        rtol=1e-12,
    )


def test_taylor_feature_kernel_and_causal_value_edit():
    q = torch.ones(3, dtype=DTYPE)
    k = q.new_tensor([0, log(2), log(4)])
    v = q.new_tensor([[2], [4], [6]])
    allowed = torch.ones(3, 3, dtype=torch.bool).tril()
    scores = (q[:, None] * k).masked_fill(~allowed, -torch.inf)
    exact = scores.softmax(dim=-1) @ v
    torch.testing.assert_close(exact.flatten(), q.new_tensor([2, 10 / 3, 34 / 7]))
    degree_zero = causal_linear_attention(taylor_positive_features(q, 0),
                                          taylor_positive_features(k, 0), v)
    torch.testing.assert_close(degree_zero.flatten(), q.new_tensor([2, 3, 4]))
    error_by_degree = []
    for degree in (0, 1, 2, 4, 16):
        q_features = taylor_positive_features(q, degree)
        k_features = taylor_positive_features(k, degree)
        read = causal_linear_attention(q_features, k_features, v)
        error_by_degree.append((read - exact).abs().max().item())
    assert all(earlier > later for earlier, later in zip(error_by_degree, error_by_degree[1:]))
    assert error_by_degree[-1] < 1e-12

    degree_one = taylor_positive_features(k, 1)
    torch.testing.assert_close(degree_one, torch.stack((torch.ones_like(k), k), dim=-1))
    degree_two = taylor_positive_features(k, 2)
    torch.testing.assert_close(degree_two[:, 2], k.square() / 2**0.5)
    edited_v = v.clone()
    edited_v[-1, 0] = 9
    q_features = taylor_positive_features(q, 1)
    change = (causal_linear_attention(q_features, degree_one, edited_v)
              - causal_linear_attention(q_features, degree_one, v))
    expected_last = 3 * (1 + log(4)) / (3 + log(2) + log(4))
    torch.testing.assert_close(change.flatten(), q.new_tensor([0, 0, expected_last]))


def test_taylor_boundary_and_derivative():
    zero = torch.tensor(0.0, dtype=DTYPE, requires_grad=True)
    features = taylor_positive_features(zero, 3)
    torch.testing.assert_close(features, zero.new_tensor([1, 0, 0, 0]))
    torch.testing.assert_close(torch.autograd.grad(features.sum(), zero)[0], zero.new_tensor(1))
    torch.testing.assert_close(
        torch.autograd.grad(taylor_positive_features(zero, 0).sum(), zero)[0], zero.new_tensor(0)
    )
    with pytest.raises(ValueError, match="nonnegative scalars"):
        taylor_positive_features(zero.new_tensor(-1), 3)
    with pytest.raises(ValueError, match="finite"):
        taylor_positive_features(zero.new_tensor(float("inf")), 3)
    with pytest.raises(ValueError, match="nonnegative integer"):
        taylor_positive_features(zero, -1)


@pytest.mark.parametrize("read", [causal_linear_attention, causal_feature_attention_explicit])
def test_feature_mass_and_zeros(read):
    q_features = torch.tensor([[1.0, 0], [0, 1]], dtype=DTYPE)
    k_features = q_features.clone()
    v = q_features.new_tensor([[7.0], [-1.0]])
    torch.testing.assert_close(read(q_features, k_features, v), v)
    with pytest.raises(ValueError, match="positive mass"):
        read(q_features, k_features.flip(0), v)
    with pytest.raises(ValueError, match="nonnegative features"):
        read(-q_features, k_features, v)
    with pytest.raises(ValueError, match="finite"):
        read(q_features * float("nan"), k_features, v)

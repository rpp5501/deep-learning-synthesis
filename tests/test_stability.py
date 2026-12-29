import math

import pytest
import torch
from torch.nn import functional as F

from scripts.predictions import GO, HOME, PAD, START, STOP
from scripts.stability import (
    additive_positions, gated_feedforward, logits, qk_scores, relative_bias, rms_norm, rotary,
)
from scripts.transformer import Transformer


close = torch.testing.assert_close


def test_control_matches_working_decoder_and_parameter_gradients():
    model = Transformer(width=6, heads=3, seed=12)
    x = torch.tensor([[START, GO, PAD, HOME], [START, GO, HOME, STOP]])
    actual = logits(model, x)
    expected = model(x)
    close(actual, expected, rtol=0, atol=1e-12)

    cotangent = torch.linspace(-1., 1., actual.numel(), dtype=actual.dtype).reshape_as(actual)
    params = tuple(model.parameters())
    for result, reference in zip(
        torch.autograd.grad(actual, params, cotangent),
        torch.autograd.grad(expected, params, cotangent),
    ):
        close(result, reference, rtol=0, atol=1e-12)


def test_position_pairs_and_rotation_sign():
    positions = torch.tensor([0., math.pi / 2], dtype=torch.float64)
    expected = positions.new_tensor([
        [1., 0., 1., 0.], [0., 1., math.cos(math.pi / 200), math.sin(math.pi / 200)],
    ])
    close(additive_positions(positions, 4), expected, rtol=0, atol=1e-12)
    odd = additive_positions(positions, 3)
    close(odd[:, 2], (positions * 10000 ** (-2/3)).cos())

    q = positions.new_tensor([[1., 0., 0., 0.], [1., 0., 0., 0.]])
    k = positions.new_tensor([[0., 1., 0., 0.], [0., 1., 0., 0.]])
    rotated_q, rotated_k = rotary(q, positions), rotary(k, positions)
    close(rotated_q, q.new_tensor([[1., 0., 0., 0.], [0., 1., 0., 0.]]), rtol=0, atol=1e-12)
    close(rotated_q @ rotated_k.T, q.new_tensor([[0., -1.], [1., 0.]]), rtol=0, atol=1e-12)
    close(relative_bias(q.new_tensor([0., 2., 5.])), q.new_tensor([
        [0., -1., -2.5], [-1., 0., -1.5], [-2.5, -1.5, 0.],
    ]))


@pytest.mark.parametrize("position", ["none", "relative", "rotary"])
def test_shift_invariance_beyond_learned_capacity(position):
    model = Transformer(capacity=2)
    x = torch.tensor([[START, GO, HOME, STOP, GO]])
    actual = logits(model, x, position=position)
    offset = 19 if position == "rotary" else 10**16
    shifted = logits(model, x, position=position, offset=offset)
    close(shifted, actual, rtol=0, atol=1e-12)


def test_absolute_positions_and_rotary_stretch_change_the_result():
    model = Transformer(capacity=3, seed=51)
    x = torch.tensor([[START, GO]])
    for position in ("learned", "additive"):
        assert not torch.allclose(logits(model, x, position=position),
                                  logits(model, x, position=position, offset=1))

    x = x.repeat(1, 3)
    assert logits(model, x, position="additive").shape == (1, 6, 3)
    with pytest.raises(ValueError, match="positional capacity"):
        logits(model, x)
    assert not torch.allclose(logits(model, x, position="rotary"),
                              logits(model, x, position="rotary", stretch=2.0))
    close(logits(model, x, position="rotary", stretch=2.0),
          logits(model, x, position="rotary", offset=-7, stretch=2.0), rtol=0, atol=1e-12)


@pytest.mark.parametrize("position", ["learned", "none", "additive", "relative", "rotary"])
def test_variants_keep_padding_keys_and_future_tokens_invisible(position):
    model = Transformer()
    x = torch.tensor([[START, PAD, GO, STOP], [START, GO, HOME, PAD]])
    valid = x != PAD
    baseline = logits(model, x, position=position)
    assert torch.isfinite(baseline).all()
    changed_pad = x.masked_fill(~valid, HOME)
    close(logits(model, changed_pad, valid, position=position)[valid], baseline[valid])
    changed_future = x.clone()
    changed_future[:, 2:] = GO
    close(logits(model, changed_future, valid, position=position)[:, :2], baseline[:, :2])


def test_cosine_scores_zero_rows_and_scale():
    q = torch.tensor([[3., 4.], [0., 0.]], dtype=torch.float64, requires_grad=True)
    k = torch.tensor([[1., 0.], [0., 0.]], dtype=q.dtype, requires_grad=True)
    scores = qk_scores(q, k, 2.5)
    close(scores, q.new_tensor([[1.5, 0.], [0., 0.]]))
    close(qk_scores(3 * q, 7 * k, 2.5), scores)
    close(qk_scores(q, k), q.new_tensor([[3 / math.sqrt(2), 0.], [0., 0.]]))
    for derivative in torch.autograd.grad(scores.sum(), (q, k)):
        assert torch.isfinite(derivative).all()
        close(derivative[1], q.new_zeros(2))


def test_rms_keeps_constant_rows_and_gated_branch_gradients():
    model = Transformer(width=2, heads=1, hidden=3)
    block = model.blocks[0]
    rows = model.tokens.weight.new_tensor([[2., 2.], [0., 0.], [1., -3.]])
    gain = rows.new_tensor([3., 0.5])
    expected = rows / (rows.square().mean(-1, keepdim=True) + 0.25).sqrt() * gain
    close(rms_norm(rows, gain, eps=0.25), expected)

    gate = torch.full_like(block.up.weight, 0.2, requires_grad=True)
    actual = gated_feedforward(rows, block, gate)
    preactivation = rows @ gate.T
    hidden = preactivation * preactivation.sigmoid() * (rows @ block.up.weight.T)
    expected = hidden @ block.down.weight.T
    close(actual, expected)
    derivative, = torch.autograd.grad(actual.square().sum(), (gate,))
    assert derivative.isfinite().all() and derivative.count_nonzero() > 0


def test_combined_post_rms_cosine_relative_and_gate_against_sdpa():
    model = Transformer(width=4, heads=2, layers=1, hidden=6, seed=32)
    block = model.blocks[0]
    x = torch.tensor([[START, GO, PAD, HOME]])
    gate = torch.full_like(block.up.weight, 0.25, requires_grad=True)
    with torch.no_grad():
        for layer in (block.ln1, block.ln2, model.norm):
            layer.weight.copy_(gate.new_tensor([0.8, 1.1, 0.9, 1.2]))
            layer.bias.copy_(gate.new_tensor([0.1, -0.2, 0.3, 0.4]))

    def normalize(rows, layer):
        length = torch.linalg.vector_norm(rows, dim=-1, keepdim=True)
        return layer.weight * rows / (length.square() / rows.shape[-1] + layer.eps).sqrt()

    state = model.tokens(x)
    query, key, value = (projection(state).unflatten(-1, (2, 2)).transpose(1, 2)
                         for projection in (block.q, block.k, block.v))
    bias = state.new_tensor([[0., -torch.inf, -torch.inf, -torch.inf],
                             [-0.5, 0., -torch.inf, -torch.inf],
                             [-1., -0.5, -torch.inf, -torch.inf],
                             [-1.5, -1., -torch.inf, 0.]])
    read = F.scaled_dot_product_attention(F.normalize(query, dim=-1), F.normalize(key, dim=-1),
                                          value, attn_mask=bias, scale=2.0)
    state = normalize(state + block.o(read.transpose(1, 2).flatten(-2)), block.ln1)
    value_branch = block.up(state)
    gate_branch = state @ gate.T
    state = normalize(state + block.down(value_branch * gate_branch * gate_branch.sigmoid()), block.ln2)
    expected = model.readout(normalize(state, model.norm))
    actual = logits(model, x, position="relative", order="post", norm="rms", qk_scale=2.0, gate=[gate])
    close(actual, expected, rtol=0, atol=1e-12)
    params = (gate, block.q.weight, model.norm.weight)
    for result, reference in zip(torch.autograd.grad(actual.square().sum(), params),
                                 torch.autograd.grad(expected.square().sum(), params)):
        close(result, reference, rtol=0, atol=1e-12)


@pytest.mark.parametrize(("options", "message"), [
    ({"position": "bad"}, "unknown position"),
    ({"position": "rotary", "stretch": 0.0}, "stretch must be"),
    ({"position": "additive", "stretch": 2.0}, "stretch is available"),
    ({"offset": 0.5}, "offset must be an integer"),
    ({"offset": -1}, "positional capacity"),
    ({"order": "bad"}, "order must be"),
    ({"norm": "bad"}, "norm must be"),
    ({"qk_scale": 0.0}, "qk_scale must be"),
    ({"qk_scale": math.inf}, "qk_scale must be"),
    ({"gate": []}, "one gate matrix"),
    ({"gate": [torch.ones(2, 3)]}, "shape"),
    ({"gate": [torch.ones(16, 8)]}, "device and dtype"),
])
def test_invalid_options(options, message):
    with pytest.raises(ValueError, match=message):
        logits(Transformer(layers=1), torch.tensor([[START, GO]]), **options)


def test_invalid_mask_and_odd_rotary_head():
    model = Transformer(width=6, heads=2)
    x = torch.tensor([[START, GO]])
    with pytest.raises(ValueError, match="Boolean input mask"):
        logits(model, x, valid=torch.ones_like(x))
    with pytest.raises(ValueError, match="first token"):
        logits(model, x, valid=torch.zeros_like(x, dtype=torch.bool))
    with pytest.raises(ValueError, match="even head dimension"):
        logits(model, x, position="rotary")

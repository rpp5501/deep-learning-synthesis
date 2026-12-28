from math import sqrt

import pytest
import torch
from torch import nn

from scripts.predictions import GO, HOME, PAD, START, STOP, UNK
from scripts.transformer import Transformer, cache_bytes, fixed_model, visible


def test_constructor_sets_precision_shapes_and_seed():
    rng_before = torch.random.get_rng_state()
    model = Transformer()
    other = Transformer()
    assert torch.equal(torch.random.get_rng_state(), rng_before)
    assert len(model.blocks) == 2
    assert model.tokens.weight.shape == (6, 8)
    assert model.positions.weight.shape == (8, 8)
    assert model.readout.weight.shape == (3, 8)
    for module in model.modules():
        if isinstance(module, nn.Linear):
            assert module.bias is None
        if isinstance(module, nn.LayerNorm):
            assert module.elementwise_affine and module.eps == 1e-5
    for param, repeated in zip(model.parameters(), other.parameters()):
        assert param.device.type == "cpu"
        assert param.dtype == torch.float64
        assert torch.equal(param, repeated)


def test_fixed_attention_residuals_and_logits():
    model = fixed_model()
    captured = {}

    def capture_read(_, args):
        captured["read"] = args[0]

    def capture_state(_, args):
        captured["state"] = args[0]

    with model.blocks[0].o.register_forward_pre_hook(capture_read):
        with model.norm.register_forward_pre_hook(capture_state):
            actual = model(torch.tensor([[START, GO]]))

    scale = 1 / sqrt(1 + 1e-5)
    read = torch.tensor([1, 0.5, 0, -1], dtype=torch.float64) * scale
    torch.testing.assert_close(captured["read"][0, 1], read, rtol=0, atol=1e-12)

    after_attention = (1 + scale, 1 + scale / 2, -1, -1 - scale)
    mean = sum(after_attention) / 4
    variance = sum((entry - mean) ** 2 for entry in after_attention) / 4
    increase = (after_attention[0] - mean) / sqrt(variance + 1e-5)
    after_feedforward = (after_attention[0] + increase, *after_attention[1:])
    torch.testing.assert_close(captured["state"][0, 1], read.new_tensor(after_feedforward))

    mean = sum(after_feedforward) / 4
    variance = sum((entry - mean) ** 2 for entry in after_feedforward) / 4
    expected = read.new_tensor([(entry - mean) / sqrt(variance + 1e-5)
                                for entry in after_feedforward[:3]])
    torch.testing.assert_close(actual[0, 1], expected, rtol=0, atol=1e-12)


def test_visible_prefix_is_fully_visible_to_every_new_query():
    mask = visible(2, 3)
    assert mask.dtype == torch.bool
    assert mask.tolist() == [
        [True, True, True, False, False],
        [True, True, True, True, False],
        [True, True, True, True, True],
    ]
    assert visible(3, 0).shape == (0, 3)
    with pytest.raises(ValueError, match="nonnegative"):
        visible(-1, 3)


def test_padded_keys_and_future_tokens_are_invisible():
    model = Transformer()
    x = torch.tensor([[START, PAD, GO], [START, GO, PAD]])
    valid = x != PAD
    baseline = model(x)
    assert baseline.shape == (2, 3, 3)
    assert torch.isfinite(baseline).all()
    changed = model(x.masked_fill(~valid, HOME), valid)
    torch.testing.assert_close(changed[valid], baseline[valid], rtol=0, atol=1e-12)
    torch.testing.assert_close(model(x[1:2, :2]), baseline[1:2, :2], rtol=0, atol=1e-12)

    new_future = x.clone()
    new_future[0, 2] = HOME
    torch.testing.assert_close(model(new_future)[:, :2], baseline[:, :2], rtol=0, atol=1e-12)


@pytest.mark.parametrize("chunks", [(5,), (1, 1, 1, 1, 1), (2, 3), (1, 3, 1)])
@torch.no_grad()
def test_batched_cache_matches_dense_and_preserves_each_layer(chunks):
    model = Transformer(width=6, heads=3, layers=2)
    x = torch.tensor([[START, GO, GO, HOME, STOP], [START, UNK, HOME, GO, HOME]])
    dense = model(x)
    cache = None
    start = 0
    for chunk in chunks:
        end = start + chunk
        previous = cache
        logits, cache = model.append(x[:, start:end], cache)
        torch.testing.assert_close(logits, dense[:, start:end], rtol=0, atol=1e-12)
        assert len(cache) == 2
        assert cache_bytes(cache) == 2 * 2 * 2 * 3 * end * 2 * 8
        for layer, (keys, values) in enumerate(cache):
            assert keys.shape == values.shape == (2, 3, end, 2)
            if previous is not None:
                old_keys, old_values = previous[layer]
                torch.testing.assert_close(keys[:, :, :start], old_keys, rtol=0, atol=0)
                torch.testing.assert_close(values[:, :, :start], old_values, rtol=0, atol=0)
        start = end
    assert start == x.shape[1]


def test_upper_left_mask_fails_after_a_nonempty_prefix():
    model = fixed_model()
    x = torch.tensor([[START, GO, HOME]])
    prefix_logits, prefix = model.append(x[:, :1])
    broken_prefix_logits, _ = model.append(x[:, :1], broken=True)
    torch.testing.assert_close(prefix_logits, broken_prefix_logits, rtol=0, atol=0)

    correct, cache = model.append(x[:, 1:], prefix)
    broken, broken_cache = model.append(x[:, 1:], prefix, broken=True)
    torch.testing.assert_close(correct, model(x)[:, 1:], rtol=0, atol=1e-12)
    assert (correct[:, 0] - broken[:, 0]).abs().max() > 0.1
    for actual, expected in zip(broken_cache[0], cache[0]):
        torch.testing.assert_close(actual, expected, rtol=0, atol=0)


@pytest.mark.parametrize("options", [
    {"width": 5, "heads": 2}, {"heads": 0}, {"layers": 0}, {"hidden": 0}, {"capacity": 0},
])
def test_invalid_model_dimensions(options):
    with pytest.raises(ValueError):
        Transformer(**options)


@pytest.mark.parametrize(("x", "message"), [
    (torch.tensor([START]), "nonempty"),
    (torch.empty(0, 2, dtype=torch.long), "nonempty"),
    (torch.empty(2, 0, dtype=torch.long), "nonempty"),
    (torch.tensor([[1.0]]), "integers"),
    (torch.tensor([[-1]]), "vocabulary"),
    (torch.tensor([[6]]), "vocabulary"),
])
def test_invalid_input_ids(x, message):
    model = Transformer()
    with pytest.raises(ValueError, match=message):
        model(x)
    with pytest.raises(ValueError, match=message):
        model.append(x)


def test_mask_capacity_and_padded_append_errors():
    model = Transformer(capacity=2)
    x = torch.tensor([[START, GO, HOME]])
    with pytest.raises(ValueError, match="positional capacity"):
        model(x)
    with pytest.raises(ValueError, match="Boolean input mask"):
        model(x, torch.ones_like(x))
    with pytest.raises(ValueError, match="Boolean input mask"):
        model(x, torch.ones(3, dtype=torch.bool))
    with pytest.raises(ValueError, match="first token"):
        model(torch.tensor([[START, GO], [PAD, HOME]]))
    with pytest.raises(ValueError, match="unpadded"):
        model.append(torch.tensor([[START, PAD]]))

    _, cache = model.append(x[:, :1])
    model.append(x[:, 1:2], cache)
    with pytest.raises(ValueError, match="positional capacity"):
        model.append(x[:, 1:], cache)


def test_cache_shape_and_dtype_errors():
    model = Transformer()
    x = torch.tensor([[START, GO], [START, HOME]])
    _, cache = model.append(x[:, :1])
    keys, values = cache[0]
    with pytest.raises(ValueError, match="per block"):
        model.append(x[:, 1:], cache[:1])
    with pytest.raises(ValueError, match="key-value pair"):
        model.append(x[:, 1:], ((keys,), cache[1]))
    with pytest.raises(ValueError, match="share shape"):
        model.append(x[:1, 1:], cache)
    with pytest.raises(ValueError, match="share shape"):
        model.append(x[:, 1:], ((keys, values[..., :1]), cache[1]))
    with pytest.raises(ValueError, match="share shape"):
        model.append(x[:, 1:], (cache[0], (keys[:, :, :0], values[:, :, :0])))
    with pytest.raises(ValueError, match="device and dtype"):
        model.append(x[:, 1:], ((keys.float(), values), cache[1]))

from copy import deepcopy
from itertools import product
from math import sqrt

import pytest
import torch

from scripts.grouped import GroupedDecoder
from scripts.predictions import GO, HOME, PAD, START, STOP, UNK
from scripts.transformer import EPS, Transformer, cache_bytes, fixed_model


@torch.no_grad()
def _tied_reference(model, groups):
    """Keep the full M4 projections and copy one head into every head of its group."""
    tied = deepcopy(model)
    per_group = model.heads // groups
    width = model.head_dim
    for block in tied.blocks:
        for projection in (block.k, block.v):
            for group in range(groups):
                start = group * per_group * width
                for head in range(1, per_group):
                    target = start + head * width
                    projection.weight[target:target + width].copy_(
                        projection.weight[start:start + width]
                    )
    return tied


@pytest.mark.parametrize("groups", [1, 2, 4])
@torch.no_grad()
def test_every_partition_matches_repeated_m4_and_keeps_compact_cache(groups):
    model = Transformer(width=12, heads=4, layers=2, seed=9)
    decoder = GroupedDecoder(model, groups)
    reference = model if groups == model.heads else _tied_reference(model, groups)
    x = torch.tensor([[START, GO, GO, HOME, STOP], [START, UNK, HOME, GO, HOME]])
    batch, length = x.shape
    layer_count = len(model.blocks)
    full_logits = reference(x)
    cached_references = {}
    for end in range(1, length + 1):
        prefix = x[:, :end]
        torch.testing.assert_close(reference(prefix), full_logits[:, :end], rtol=0, atol=1e-12)
        _, cached_references[end] = reference.append(prefix)

    for cuts in product((False, True), repeat=length - 1):
        ends = [end for end, cut in enumerate(cuts, start=1) if cut] + [length]
        start, cache = 0, None
        for end in ends:
            old_cache = cache
            logits, cache = decoder.append(x[:, start:end], old_cache)
            torch.testing.assert_close(logits, full_logits[:, start:end], rtol=0, atol=1e-12)
            assert not logits.requires_grad
            assert len(cache) == layer_count
            assert cache_bytes(cache) == 2 * layer_count * batch * groups * end * model.head_dim * 8
            for layer, pair in enumerate(cache):
                for kind, tensor in enumerate(pair):
                    assert tensor.shape == (batch, groups, end, model.head_dim)
                    assert tensor.untyped_storage().nbytes() == tensor.numel() * tensor.element_size()
                    expected = cached_references[end][layer][kind][:, ::model.heads // groups]
                    torch.testing.assert_close(tensor, expected, rtol=0, atol=1e-12)
                    if old_cache is not None:
                        old = old_cache[layer][kind]
                        assert torch.equal(tensor[:, :, :start], old)
            start = end


@torch.no_grad()
def test_two_separate_queries_read_shared_values_differently():
    model = fixed_model()
    shared = GroupedDecoder(model, groups=1)
    x = torch.tensor([[START, GO]])
    captured = []

    def capture_read(_, args):
        captured.append(args[0][0, 0])

    _, prefix = shared.append(x[:, :1])
    with shared._model.blocks[0].block.o.register_forward_pre_hook(capture_read):
        logits, cache = shared.append(x[:, 1:], prefix)

    read = x.new_tensor([[1, 0.5], [1, 0]], dtype=torch.float64) / sqrt(1 + EPS)
    torch.testing.assert_close(captured[0].reshape(2, 2), read, rtol=0, atol=1e-12)
    torch.testing.assert_close(logits, _tied_reference(model, 1)(x)[:, 1:], rtol=0, atol=1e-12)
    assert (logits - model(x)[:, 1:]).abs().max() > 0.1
    assert cache_bytes(cache) == 64


@torch.no_grad()
def test_decoder_is_a_frozen_snapshot_with_compact_projection_weights():
    model = Transformer(width=8, heads=4, layers=2).float()
    before = deepcopy(model.state_dict())
    rng_before = torch.random.get_rng_state()
    decoder = GroupedDecoder(model, groups=2)
    assert torch.equal(torch.random.get_rng_state(), rng_before)
    for name, parameter in model.state_dict().items():
        assert torch.equal(parameter, before[name])
    assert all(not parameter.requires_grad for parameter in decoder._model.parameters())
    assert all(not module.training for module in decoder._model.modules())
    for block in decoder._model.blocks:
        assert block.block.q.weight.shape == (8, 8)
        for projection in (block.block.k, block.block.v):
            assert projection.weight.shape == (4, 8)
            assert projection.weight.untyped_storage().nbytes() == 4 * 8 * 4

    x = torch.tensor([[START, GO]], dtype=torch.int32)
    logits, cache = decoder.append(x)
    assert cache_bytes(cache) == 2 * 2 * 1 * 2 * 2 * 2 * 4
    model.readout.weight.zero_()
    repeated, _ = decoder.append(x)
    assert torch.equal(logits, repeated)
    assert (logits - model(x)).abs().max() > 0.1


@pytest.mark.parametrize("groups", [0, -1, 3, 5, 2.0, True, None])
def test_group_count_must_be_a_positive_integer_divisor(groups):
    with pytest.raises(ValueError, match="positive integer divisor"):
        GroupedDecoder(Transformer(heads=4), groups)


@pytest.mark.parametrize(("x", "message"), [
    ([[START]], "nonempty"),
    (torch.tensor([START]), "nonempty"),
    (torch.empty(0, 2, dtype=torch.long), "nonempty"),
    (torch.empty(2, 0, dtype=torch.long), "nonempty"),
    (torch.tensor([[1.0]]), "integers"),
    (torch.empty((1, 1), dtype=torch.long, device="meta"), "integers"),
    (torch.tensor([[-1]]), "vocabulary"),
    (torch.tensor([[6]]), "vocabulary"),
    (torch.tensor([[START, PAD]]), "unpadded"),
    (torch.tensor([[START, GO, HOME]]), "positional capacity"),
])
def test_invalid_ids(x, message):
    decoder = GroupedDecoder(Transformer(capacity=2), groups=1)
    with pytest.raises(ValueError, match=message):
        decoder.append(x)


def test_cache_checks_layers_pairs_batch_groups_width_prefix_dtype_and_device():
    model = Transformer(capacity=2)
    decoder = GroupedDecoder(model, groups=1)
    x = torch.tensor([[START, GO], [START, HOME]])
    _, cache = decoder.append(x[:, :1])
    keys, values = cache[0]
    _, full_heads = model.append(x[:, :1])
    bad_caches = [
        (list(cache), "per block"),
        (cache[:1], "per block"),
        (((keys,), cache[1]), "key-value pair"),
        (([keys, values], cache[1]), "key-value pair"),
        (((None, values), cache[1]), "key and value tensors"),
        (((keys.squeeze(1), values), cache[1]), "key and value tensors"),
        (((keys, None), cache[1]), "key and value tensors"),
        (((keys[:1], values[:1]), cache[1]), "share shape"),
        (((keys, values[..., :1]), cache[1]), "share shape"),
        (((keys, values[:, :, :0]), cache[1]), "share shape"),
        ((cache[0], (keys[:, :, :0], values[:, :, :0])), "share shape"),
        (full_heads, "share shape"),
        (((keys, values.float()), cache[1]), "device and dtype"),
        (((keys.to("meta"), values), cache[1]), "device and dtype"),
    ]
    for invalid, message in bad_caches:
        with pytest.raises(ValueError, match=message):
            decoder.append(x[:, 1:], invalid)

    empty = tuple((k[:, :, :0], v[:, :, :0]) for k, v in cache)
    empty_logits, _ = decoder.append(x, empty)
    direct_logits, full_cache = decoder.append(x)
    assert torch.equal(empty_logits, direct_logits)
    with pytest.raises(ValueError, match="positional capacity"):
        decoder.append(x[:, 1:], full_cache)

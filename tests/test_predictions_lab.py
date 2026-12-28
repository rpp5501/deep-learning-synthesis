import math

import pytest
import torch

from scripts.predictions import (
    GO,
    HELD,
    HOME,
    PAD,
    START,
    STOP,
    TRAIN,
    UNK,
    TinyDecoder,
    batch,
    bigram,
    bigram_nll,
    decode,
    encode,
    nll,
    sample,
    two_step_tree,
)
from scripts.run_lab import run


def test_batch_and_empirical_likelihood():
    x, y, valid = batch(TRAIN)
    assert x.tolist() == [[START, GO, GO], [START, GO, PAD], [START, GO, HOME]]
    assert y.tolist() == [[GO, GO, STOP], [GO, STOP, PAD], [GO, HOME, STOP]]
    assert valid.tolist() == [[True, True, True], [True, True, False], [True, True, True]]
    assert decode(encode("go home")) == "go home"
    assert encode("go away") == [GO, UNK]
    assert decode(encode("go away")) == "go ?"

    table = bigram(TRAIN)
    ref = torch.zeros((6, 3), dtype=torch.float64)
    ref[START, 0] = 1.0
    ref[GO] = torch.tensor([0.25, 0.25, 0.5], dtype=ref.dtype)
    ref[HOME, STOP - GO] = 1.0
    torch.testing.assert_close(table, ref)
    assert bigram_nll(table, TRAIN) == pytest.approx(6 * math.log(2) / 8)
    assert bigram_nll(table, HELD) == pytest.approx(math.log(2))
    assert math.isinf(bigram_nll(bigram(("go",)), ("go home",)))


def test_loss_excludes_padding_and_scores_stop():
    probs = torch.tensor(
        [[[0.5, 0.25, 0.25], [0.25, 0.25, 0.5], [0.89, 0.01, 0.1]]],
        dtype=torch.float64,
    )
    logits = probs.log().requires_grad_()
    targets = torch.tensor([[GO, STOP, HOME]])
    scored = torch.tensor([[True, True, False]])
    loss = nll(logits, targets, scored)
    assert loss.item() == pytest.approx(math.log(2))

    loss.backward()
    expected = torch.tensor(
        [[[-0.25, 0.125, 0.125], [0.125, 0.125, -0.25], [0.0, 0.0, 0.0]]],
        dtype=logits.dtype,
    )
    torch.testing.assert_close(logits.grad, expected)


@torch.inference_mode()
def test_decoder_excludes_future_and_padded_keys_independently():
    model = TinyDecoder(seed=11)
    x, _, valid = batch(HELD)
    changed = x.clone()
    changed[:, -1] = GO
    reference = model(x, valid)
    torch.testing.assert_close(model(changed, valid)[:, :-1], reference[:, :-1])
    assert not torch.allclose(
        model(changed, valid, causal=False)[:, :-1], model(x, valid, causal=False)[:, :-1]
    )

    x, _, valid = batch(TRAIN)
    changed = x.clone()
    changed[~valid] = HOME
    reference = model(x, valid, causal=False)[valid]
    torch.testing.assert_close(model(changed, valid, causal=False)[valid], reference)
    assert not torch.allclose(model(changed, causal=False)[valid], reference)


@torch.inference_mode()
def test_cache_matches_batched_forward_and_projects_one_position():
    model = TinyDecoder(seed=11)
    tokens = torch.tensor([[START, GO, GO, HOME], [START, GO, HOME, GO]])
    expected = model(tokens)
    projections = []

    def record_positions(_layer, args):
        projections.append(args[0].size(1))

    handles = [layer.register_forward_pre_hook(record_positions) for layer in (model.key, model.value)]
    cache = None
    try:
        for position, column in enumerate(tokens.unbind(dim=1)):
            actual, cache = model.step(column, cache)
            torch.testing.assert_close(actual, expected[:, position], atol=1e-10, rtol=1e-10)
            assert cache.keys.shape[:2] == cache.values.shape[:2] == (2, position + 1)
    finally:
        for handle in handles:
            handle.remove()

    assert projections == [1] * (2 * tokens.size(1))


def test_sampling_preserves_seed_and_distinguishes_stop_from_cap():
    def choices(prefix):
        assert prefix[0] == START and STOP not in prefix
        return (0.6, 0.4, 0.0) if len(prefix) == 1 else (0.0, 0.0, 1.0)

    before = torch.random.get_rng_state()
    result, truncated = sample(choices, seed=23, max_tokens=2)
    assert result in ([GO], [HOME]) and not truncated
    assert sample(choices, seed=23, max_tokens=2) == (result, False)
    assert torch.equal(torch.random.get_rng_state(), before)
    assert sample(lambda _: (1., 0., 0.), max_tokens=4) == ([GO] * 4, True)
    assert sample(lambda _: (0., 0., 1.)) == ([], False)

    paths = dict(two_step_tree())
    assert paths == pytest.approx({"AA": 0.33, "AB": 0.27, "BA": 0.36, "BB": 0.04})
    assert max(paths, key=paths.__getitem__) == "BA"


def test_predictions_lab():
    run("06-predictions.ipynb")

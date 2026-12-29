from math import exp, log

import pytest
import torch
from torch.nn import functional as F

from scripts.predictions import (
    GO, HELD, HOME, PAD, START, STOP, TRAIN, UNK,
    TinyDecoder, batch, bigram, bigram_nll, decode, decoder_nll, encode,
    fit_decoder, nll, sample, two_step_tree,
)


def test_tokens_and_shifted_batch():
    assert encode("go  snow\thome") == [GO, UNK, HOME]
    assert decode(encode("go  snow\thome")) == "go ? home"
    for text in (*TRAIN, *HELD):
        assert decode(encode(text)) == text

    x, y, valid = batch(TRAIN)
    assert x.tolist() == [[START, GO, GO], [START, GO, PAD], [START, GO, HOME]]
    assert y.tolist() == [[GO, GO, STOP], [GO, STOP, PAD], [GO, HOME, STOP]]
    assert valid.tolist() == [[True, True, True], [True, True, False], [True, True, True]]
    assert batch([""])[1].tolist() == [[STOP]]
    with pytest.raises(ValueError, match="UNK"):
        batch(["go snow"])


def test_bigram_probabilities_and_token_mean():
    table = bigram(TRAIN)
    reference = torch.zeros(6, 3, dtype=torch.float64)
    reference[START] = torch.tensor([1., 0., 0.])
    reference[GO] = torch.tensor([.25, .25, .5])
    reference[HOME] = torch.tensor([0., 0., 1.])
    torch.testing.assert_close(table, reference)
    assert bigram_nll(table, TRAIN) == pytest.approx(3 * log(2) / 4)
    assert bigram_nll(table, HELD) == pytest.approx(log(2))
    assert exp(bigram_nll(table, HELD)) == pytest.approx(2.)
    assert bigram_nll(table, ("home",)) == float("inf")


def test_nll_and_gradient_against_manual_calculation():
    _, y, valid = batch(("go", "go home"))
    logits = torch.arange(18, dtype=torch.float64).reshape(2, 3, 3) / 4
    logits.requires_grad_()

    loss = nll(logits, y, valid)
    summands = []
    reference_grad = torch.zeros_like(logits)
    for row, time in valid.nonzero().tolist():
        target = int(y[row, time] - GO)
        unnormalized = [exp(score) for score in logits[row, time].tolist()]
        total = sum(unnormalized)
        summands.append(-log(unnormalized[target] / total))
        for col, weight in enumerate(unnormalized):
            reference_grad[row, time, col] = (weight / total - (col == target)) / 5

    assert loss.item() == pytest.approx(sum(summands) / 5)
    loss.backward()
    torch.testing.assert_close(logits.grad, reference_grad, atol=1e-12, rtol=0.)
    assert logits.grad[~valid].count_nonzero().item() == 0
    with pytest.raises(ValueError, match="must be scored"):
        nll(logits, y, torch.zeros_like(valid))


def test_decoder_attention_matches_functional_reference():
    model = TinyDecoder()
    x, _, valid = batch(TRAIN)
    state = model.tokens(x) + model.positions(torch.arange(x.shape[1]))
    visible = torch.ones(3, 3, dtype=torch.bool).tril() & valid[:, None, :]
    reference = F.scaled_dot_product_attention(
        model.query(state), model.key(state), model.value(state), attn_mask=visible
    )
    torch.testing.assert_close(model(x, valid), model.output(state + reference))


def test_future_change_distinguishes_causal_and_leaking_heads():
    model = TinyDecoder()
    x = torch.tensor([[START, GO, GO]])
    changed = torch.tensor([[START, GO, HOME]])
    torch.testing.assert_close(model(x)[:, :2], model(changed)[:, :2], atol=1e-12, rtol=0.)
    leakage = model(x, causal=False)[:, :2] - model(changed, causal=False)[:, :2]
    assert leakage.abs().max().item() > 1e-6


@pytest.mark.parametrize("causal", [True, False])
def test_padding_is_invisible_and_unscored(causal):
    model = TinyDecoder()
    x, y, valid = batch(TRAIN)
    replaced = x.masked_fill(~valid, HOME)
    baseline = model(x, valid, causal=causal)
    intervention = model(replaced, valid, causal=causal)
    torch.testing.assert_close(baseline[valid], intervention[valid], atol=1e-12, rtol=0.)
    torch.testing.assert_close(nll(baseline, y, valid), nll(intervention, y, valid))

    single, labels, visible = batch(["go"])
    unpadded = model(single, visible, causal=causal)
    torch.testing.assert_close(baseline[1, :2], unpadded[0], atol=1e-12, rtol=0.)
    torch.testing.assert_close(nll(baseline[1:2], y[1:2], valid[1:2]),
                               nll(unpadded, labels, visible))


def test_cache_matches_batched_dense_logits_and_preserves_previous_kv():
    model = TinyDecoder()
    x, _, _ = batch(("go go home", "go home go"))
    dense = model(x)
    cache = None
    for time, token in enumerate(x.unbind(dim=1)):
        previous = cache
        logits, cache = model.step(token, cache)
        torch.testing.assert_close(logits, dense[:, time], atol=1e-12, rtol=0.)
        assert cache.keys.shape == cache.values.shape == (2, time + 1, 8)
        if previous is not None:
            torch.testing.assert_close(cache.keys[:, :-1], previous.keys)
            torch.testing.assert_close(cache.values[:, :-1], previous.values)


def test_capacity_and_mask_errors():
    model = TinyDecoder(max_length=2)
    x, _, valid = batch(HELD)
    with pytest.raises(ValueError, match="positional capacity"):
        model(x)
    with pytest.raises(ValueError, match="first token"):
        model(x[:, :2], valid[:, :2] & torch.tensor([False, True]))

    _, cache = model.step(x[:, 0])
    _, cache = model.step(x[:, 1], cache)
    with pytest.raises(ValueError, match="positional capacity"):
        model.step(x[:, 2], cache)


def test_two_step_greedy_and_best_path_disagree():
    paths = dict(two_step_tree())
    assert paths == pytest.approx({"AA": .33, "AB": .27, "BA": .36, "BB": .04})
    assert sum(paths.values()) == pytest.approx(1.)
    marginal = {a: sum(paths[a + b] for b in "AB") for a in "AB"}
    assert marginal == pytest.approx({"A": .60, "B": .40})
    first = max(marginal, key=marginal.get)
    greedy = first + max("AB", key=lambda b: paths[first + b] / marginal[first])
    assert greedy == "AA"
    assert max(paths, key=paths.get) == "BA"

    # Keep the second forks fixed. Where do the two best leaves tie?
    aa = paths["AA"] / marginal["A"]
    ba = paths["BA"] / marginal["B"]
    assert ba / (aa + ba) == pytest.approx(18 / 29)


def test_sampling_stops_or_reports_truncation_and_rejects_undefined_rows():
    table = bigram(TRAIN)

    def next_probs(prefix):
        return table[prefix[-1]]

    result = sample(next_probs, seed=4)
    assert result == sample(next_probs, seed=4)
    ids, truncated = result
    assert GO == ids[0] and set(ids) <= {GO, HOME}
    assert not truncated

    loop = torch.tensor([1., 0., 0.])
    assert sample(lambda _: loop, max_tokens=3) == ([GO] * 3, True)
    assert sample(lambda _: (0., 0., 1.), max_tokens=1) == ([], False)
    assert sample(next_probs, max_tokens=0) == ([], True)
    with pytest.raises(ValueError, match="normalized"):
        sample(lambda _: table[UNK])


def test_tiny_overfit_is_separate_from_heldout_comparison():
    diagnostic = ("go go",)
    memorizer = fit_decoder(diagnostic, seed=0)
    model = fit_decoder(TRAIN, seed=0)
    assert all(p.device.type == "cpu" and p.dtype == torch.float64 for p in model.parameters())
    assert decoder_nll(memorizer, diagnostic) < .05
    assert decoder_nll(model, TRAIN) < bigram_nll(bigram(TRAIN), TRAIN)
    assert decoder_nll(model, HELD) > bigram_nll(bigram(TRAIN), HELD)

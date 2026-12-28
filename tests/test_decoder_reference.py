import pytest
import torch
from torch.nn import functional as F

from scripts.decoder_reference import compare, loss, reference
from scripts.predictions import HELD, PAD, TRAIN, batch
from scripts.transformer import Transformer


@pytest.mark.parametrize("texts", [TRAIN, HELD], ids=["train", "held"])
def test_padded_logits_loss_and_parameter_gradients_match_reference(texts):
    model = Transformer(seed=7)
    x, y, valid = batch(texts)
    padding = (0, 5 - x.size(1))
    x = F.pad(x, padding, value=PAD)
    y = F.pad(y, padding, value=PAD)
    valid = F.pad(valid, padding, value=False)
    errors = compare(model, x, y, valid)
    assert errors == pytest.approx({"logits": 0, "loss": 0, "gradients": 0}, abs=1e-12)
    assert all(parameter.grad is None for parameter in model.parameters())


def test_query_weight_gradient_matches_central_difference():
    model = Transformer(seed=7)
    x, y, valid = batch(TRAIN)
    weight = model.blocks[0].q.weight
    objective = loss(reference(model, x, valid), y, valid)
    gradient, = torch.autograd.grad(objective, weight)
    # Check the largest derivative in this projection for a measurable slope.
    index = gradient.abs().argmax().item()
    analytical = gradient.flatten()[index].item()
    assert abs(analytical) > 1e-3

    step = 1e-5
    with torch.no_grad():
        entry = weight.view(-1)[index]
        original = entry.item()
        try:
            entry.fill_(original + step)
            plus = loss(reference(model, x, valid), y, valid).item()
            entry.fill_(original - step)
            minus = loss(reference(model, x, valid), y, valid).item()
        finally:
            entry.fill_(original)
    assert (plus - minus) / (2 * step) == pytest.approx(analytical, abs=1e-9)

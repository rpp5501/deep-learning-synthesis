"""Independent functional check of the CPU transformer decoder."""

import torch
from torch import Tensor, nn
from torch.nn import functional as F

from scripts.predictions import GO, nll


def _normalize(x: Tensor, layer: nn.LayerNorm) -> Tensor:
    centered = x - x.mean(dim=-1, keepdim=True)
    variance = centered.square().mean(dim=-1, keepdim=True)
    return centered * (variance + layer.eps).rsqrt() * layer.weight + layer.bias


def reference(model: nn.Module, x: Tensor, valid: Tensor) -> Tensor:
    """Compute logits with separate SDPA calls for the decoder's heads."""
    length = x.size(1)
    triangle = torch.ones((length, length), dtype=torch.bool, device=x.device).tril()
    visible = triangle & valid.unsqueeze(1)
    tokens = F.embedding(x, model.tokens.weight, padding_idx=model.tokens.padding_idx)
    state = tokens + model.positions.weight[:length]
    for block in model.blocks:
        normalized = _normalize(state, block.ln1)
        queries = F.linear(normalized, block.q.weight).chunk(model.heads, dim=-1)
        keys = F.linear(normalized, block.k.weight).chunk(model.heads, dim=-1)
        values = F.linear(normalized, block.v.weight).chunk(model.heads, dim=-1)
        reads = [
            F.scaled_dot_product_attention(q, k, v, attn_mask=visible)
            for q, k, v in zip(queries, keys, values)
        ]
        state = state + F.linear(torch.cat(reads, dim=-1), block.o.weight)
        normalized = _normalize(state, block.ln2)
        features = F.relu(F.linear(normalized, block.up.weight))
        state = state + F.linear(features, block.down.weight)
    return F.linear(_normalize(state, model.norm), model.readout.weight)


def loss(logits: Tensor, y: Tensor, valid: Tensor) -> Tensor:
    """Average the negative log probability of the scored targets."""
    if not valid.any():
        raise ValueError("at least one target must be scored")
    log_probs = logits[valid].log_softmax(dim=-1)
    return -log_probs.gather(dim=-1, index=(y[valid] - GO).unsqueeze(-1)).mean()


def _max_error(actual: Tensor, expected: Tensor) -> float:
    return (actual.detach() - expected.detach()).abs().max().item()


def compare(model: nn.Module, x: Tensor, y: Tensor, valid: Tensor) -> dict[str, float]:
    """Compare logits, loss and every parameter gradient without setting .grad."""
    parameters = tuple(model.parameters())
    actual = model(x, valid)
    expected = reference(model, x, valid)
    actual_loss = nll(actual, y, valid)
    expected_loss = loss(expected, y, valid)
    actual_grads = torch.autograd.grad(actual_loss, parameters)
    expected_grads = torch.autograd.grad(expected_loss, parameters)
    gradient_errors = torch.stack([
        (a - b).abs().max() for a, b in zip(actual_grads, expected_grads)
    ])
    return {
        "logits": _max_error(actual, expected),
        "loss": _max_error(actual_loss, expected_loss),
        "gradients": gradient_errors.max().item(),
    }

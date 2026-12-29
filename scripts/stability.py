"""Full-sequence Transformer variants for the CPU stability lab."""

from collections.abc import Sequence
from math import isfinite, sqrt
from numbers import Real
from operator import index

import torch
from torch import Tensor, nn
from torch.nn import functional as F

from scripts.predictions import PAD
from scripts.transformer import EPS, Transformer, visible


def position_angles(positions: Tensor, width: int) -> Tensor:
    """Return the angles at each position for consecutive feature pairs."""
    if not positions.is_floating_point():
        positions = positions.to(torch.float64)
    pairs = torch.arange((width + 1) // 2, device=positions.device, dtype=positions.dtype)
    rates = 10_000.0 ** (-2 * pairs / width)
    return positions[..., None] * rates


def additive_positions(positions: Tensor, width: int) -> Tensor:
    """Return interleaved cosine and sine features, starting with cosine."""
    angles = position_angles(positions, width)
    features = torch.stack((angles.cos(), angles.sin()), dim=-1).flatten(-2)
    return features[..., :width]


def rotary(rows: Tensor, positions: Tensor) -> Tensor:
    """Rotate adjacent pairs of projection features along the last axis."""
    width = rows.shape[-1]
    if width % 2:
        raise ValueError("rotary positions require an even head dimension")
    angles = position_angles(positions.to(rows), width)
    cosine, sine = angles.cos(), angles.sin()
    even, odd = rows[..., ::2], rows[..., 1::2]
    pairs = torch.stack((even * cosine - odd * sine, even * sine + odd * cosine), dim=-1)
    return pairs.flatten(-2)


def relative_bias(positions: Tensor) -> Tensor:
    """Return the bias -|i-j|/2 for each query-key pair."""
    return -(positions[:, None] - positions[None, :]).abs() / 2


def rms_norm(rows: Tensor, gain: Tensor, eps: float = EPS) -> Tensor:
    """Scale each row by its regularized root mean square and a learned gain."""
    return rows * (rows.square().mean(dim=-1, keepdim=True) + eps).rsqrt() * gain


def _positive(value: float, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be positive and finite")


def _unit_rows(rows: Tensor) -> Tensor:
    norms = torch.linalg.vector_norm(rows, dim=-1, keepdim=True)
    zero = norms == 0
    return rows.masked_fill(zero, 0) / norms.masked_fill(zero, 1)


def qk_scores(q: Tensor, k: Tensor, scale: float | None = None) -> Tensor:
    """Use scaled dot products or scaled cosine scores, with zero rows mapped to zero."""
    if scale is None:
        return q @ k.transpose(-2, -1) / sqrt(q.shape[-1])
    _positive(scale, "qk_scale")
    return scale * (_unit_rows(q) @ _unit_rows(k).transpose(-2, -1))


def gated_feedforward(rows: Tensor, block: nn.Module, gate: Tensor) -> Tensor:
    """Multiply the value branch by a SiLU gate before the down projection."""
    return block.down(F.silu(F.linear(rows, gate)) * block.up(rows))


def _normalize(rows: Tensor, layer: nn.LayerNorm, norm: str) -> Tensor:
    if norm == "rms":
        return rms_norm(rows, layer.weight, layer.eps)
    return layer(rows)


def _gates(model: Transformer, gate: Sequence[Tensor] | None) -> tuple[Tensor | None, ...]:
    if gate is None:
        return (None,) * len(model.blocks)
    try:
        gates = tuple(gate)
    except TypeError as exc:
        raise ValueError("expected one gate matrix per block") from exc
    if len(gates) != len(model.blocks):
        raise ValueError("expected one gate matrix per block")
    for matrix, block in zip(gates, model.blocks):
        weight = block.up.weight
        if not isinstance(matrix, Tensor) or matrix.shape != weight.shape:
            raise ValueError("gate matrices must have shape [hidden,width]")
        if matrix.device != weight.device or matrix.dtype != weight.dtype:
            raise ValueError("gate matrices must match the model device and dtype")
    return gates


def logits(
    model: Transformer, x: Tensor, valid: Tensor | None = None, *,
    position: str = "learned", offset: int = 0, stretch: float = 1.0,
    order: str = "pre", norm: str = "layer", qk_scale: float | None = None,
    gate: Sequence[Tensor] | None = None,
) -> Tensor:
    """Return [B,T,3] logits with optional changes to position, normalization and branches.

    In the default control, the existing M4 parameters and operation order are
    retained. For relative and rotary positions, the residual stream starts at
    the token embeddings. Post-normalization moves the two block norms after
    their residual additions and keeps the final norm before the readout.
    """
    model._validate_ids(x)
    if valid is None:
        valid = x != PAD
    if (
        not isinstance(valid, Tensor) or valid.shape != x.shape
        or valid.dtype != torch.bool or valid.device != x.device
    ):
        raise ValueError("expected a Boolean input mask [B,T] on the input device")
    if not valid[:, 0].all():
        raise ValueError("the first token must be visible in each sequence")
    if position not in ("learned", "none", "additive", "relative", "rotary"):
        raise ValueError("unknown position option")
    if order not in ("pre", "post"):
        raise ValueError("order must be 'pre' or 'post'")
    if norm not in ("layer", "rms"):
        raise ValueError("norm must be 'layer' or 'rms'")
    try:
        offset = index(offset)
    except TypeError as exc:
        raise ValueError("offset must be an integer") from exc
    _positive(stretch, "stretch")
    if stretch != 1 and position != "rotary":
        raise ValueError("stretch is available for rotary positions")

    length = x.shape[1]
    if position == "learned" and (offset < 0 or offset + length > model.positions.num_embeddings):
        raise ValueError("sequence exceeds positional capacity")
    allowed = visible(0, length).to(x.device) & valid[:, None, None, :]
    positions = torch.arange(length, device=x.device)
    state = model.tokens(x)
    if position == "learned":
        state = state + model.positions(positions + offset)
    elif position == "additive":
        state = state + additive_positions(positions.to(state) + offset, state.shape[-1])
    elif position == "rotary":
        positions = (positions.to(state) + offset) / stretch
    # A common offset cancels from every relative distance before rounding.
    bias = relative_bias(positions.to(state)) if position == "relative" else None

    for block, matrix in zip(model.blocks, _gates(model, gate)):
        rows = _normalize(state, block.ln1, norm) if order == "pre" else state
        q = block._heads(block.q(rows))
        k = block._heads(block.k(rows))
        v = block._heads(block.v(rows))
        if position == "rotary":
            q, k = rotary(q, positions), rotary(k, positions)
        scores = qk_scores(q, k, qk_scale)
        if bias is not None:
            scores = scores + bias
        weights = scores.masked_fill(~allowed, -torch.inf).softmax(dim=-1)
        read = (weights @ v).transpose(1, 2).reshape_as(state)
        state = state + block.o(read)
        if order == "post":
            state = _normalize(state, block.ln1, norm)

        rows = _normalize(state, block.ln2, norm) if order == "pre" else state
        if matrix is None:
            state = state + block.down(block.up(rows).relu())
        else:
            state = state + gated_feedforward(rows, block, matrix)
        if order == "post":
            state = _normalize(state, block.ln2, norm)
    return model.readout(_normalize(state, model.norm, norm))

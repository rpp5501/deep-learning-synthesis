"""Matched CPU fits of the gain and offset after batch and layer normalization."""

from math import isfinite
from typing import NamedTuple

import torch
from torch import Tensor


class AffineFit(NamedTuple):
    gain: Tensor
    offset: Tensor
    loss: Tensor


def example() -> Tensor:
    """Four original-unit rows [N,D], also used as the fixed regression targets."""
    return torch.tensor(
        [[2, 4, 6], [2, 4, 9], [4, 2, 4], [4, 6, 2]],
        dtype=torch.float64,
        device="cpu",
    )


def normalize(x: Tensor, *, axis: int, eps: float = 0.0) -> Tensor:
    """Use population variance over examples (axis 0) or features (axis 1)."""
    if x.ndim != 2 or 0 in x.shape or axis not in (0, 1):
        raise ValueError("expected nonempty [N,D] rows and axis 0 or 1")
    if not isfinite(eps) or eps < 0:
        raise ValueError("epsilon must be finite and nonnegative")

    centered = x - x.mean(dim=axis, keepdim=True)
    variance = centered.square().mean(dim=axis, keepdim=True)
    if eps == 0 and (variance == 0).any():
        raise ValueError("zero epsilon requires positive variance in every group")
    return centered / (variance + eps).sqrt()


@torch.no_grad()
def fit_affine(z: Tensor, targets: Tensor, *, steps: int = 256, rate: float = 0.5) -> AffineFit:
    """Fit z * gain + offset by full-batch descent on squared error / (2N)."""
    if z.ndim != 2 or 0 in z.shape or z.shape != targets.shape:
        raise ValueError("expected matching nonempty [N,D] rows and targets")
    if steps < 0 or not isfinite(rate) or rate <= 0:
        raise ValueError("steps must be nonnegative and rate finite and positive")

    gain = z.new_ones(z.shape[1])
    offset = z.new_zeros(z.shape[1])
    for _ in range(steps):
        error = z * gain + offset - targets
        gain -= rate * (z * error).mean(dim=0)
        offset -= rate * error.mean(dim=0)
    error = z * gain + offset - targets
    loss = error.square().sum() / (2 * z.shape[0])
    return AffineFit(gain, offset, loss)

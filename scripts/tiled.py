"""Exact, first-order attention on row matrices. Educational CPU reference.

Mask True permits access. An explicit mask occupies N*M elements. For a
causal append supply prefix=P instead, so the mask is built per tile.
"""
from math import sqrt

import torch
from torch.autograd.function import once_differentiable


def _tiles(n, width):
    for i in range(0, n, width):
        yield slice(i, min(n, i + width))


def _scores(q, k, i, j, mask, prefix):
    s = (q[i] @ k[j].T) / sqrt(q.size(1))
    if not s.isfinite().all():
        raise ValueError("nonfinite score before masking")
    if prefix is not None:
        rows = torch.arange(i.start, i.stop, device=q.device)
        cols = torch.arange(j.start, j.stop, device=q.device)
        s.masked_fill_(cols > prefix + rows[:, None], -torch.inf)
    if mask is not None:
        s.masked_fill_(~mask[i, j], -torch.inf)
    return s


class _Tiled(torch.autograd.Function):
    @staticmethod
    def forward(ctx, q, k, v, mask, prefix, rows, cols):
        n, m = len(q), len(k)
        y = q.new_zeros(n, v.size(1))
        maxima = q.new_full((n, 1), -torch.inf)
        mass = q.new_zeros(n, 1)
        for i in _tiles(n, rows):
            for j in _tiles(m, cols):
                s = _scores(q, k, i, j, mask, prefix)
                new = torch.maximum(maxima[i], s.amax(1, keepdim=True))
                # A still-empty row has no origin. Use zero for the
                # subtraction only, and retain -inf as its true maximum.
                origin = new.masked_fill(new.isneginf(), 0)
                scale = (maxima[i] - origin).exp()
                w = (s - origin).exp()
                y[i].mul_(scale).add_(w @ v[j])
                mass[i].mul_(scale).add_(w.sum(1, keepdim=True))
                maxima[i] = new
        if (mass == 0).any():
            raise ValueError("each query needs at least one key")
        if not y.isfinite().all():
            raise ValueError("nonfinite weighted sum before normalization")
        y.div_(mass)
        ctx.save_for_backward(q, k, v, mask, y, maxima, mass)
        ctx.layout = prefix, rows, cols
        return y

    @staticmethod
    @once_differentiable
    def backward(ctx, grad):
        q, k, v, mask, y, maxima, mass = ctx.saved_tensors
        prefix, rows, cols = ctx.layout
        dq, dk, dv = (torch.zeros_like(x) for x in (q, k, v))
        for i in _tiles(len(q), rows):
            baseline = (grad[i] * y[i]).sum(1, keepdim=True)
            for j in _tiles(len(k), cols):
                s = _scores(q, k, i, j, mask, prefix)
                p = (s - maxima[i]).exp() / mass[i]
                dv[j].add_(p.T @ grad[i])
                ds = p * (grad[i] @ v[j].T - baseline) / sqrt(q.size(1))
                dq[i].add_(ds @ k[j])
                dk[j].add_(ds.T @ q[i])
        return dq, dk, dv, None, None, None, None


def tiled(q, k, v, allowed=None, *, prefix=None, rows=32, cols=64):
    """Return N x d_v. Use finite float32/64 inputs with representable intermediate results.

    prefix=P selects j <= P+i for an append with M=P+N. An optional
    boolean mask further restricts the permitted pairs.
    """
    if any(type(t) is not int or t <= 0 for t in (rows, cols)):
        raise ValueError("tile sizes must be positive integers")
    if any(t.ndim != 2 or 0 in t.shape for t in (q, k, v)):
        raise ValueError("expected three nonempty matrices")
    if q.size(1) != k.size(1) or len(k) != len(v):
        raise ValueError("incompatible shapes")
    if prefix is not None and (type(prefix) is not int or prefix < 0 or len(k) != prefix + len(q)):
        raise ValueError("expected M = prefix + N")
    if q.dtype not in (torch.float32, torch.float64) or any(
        t.dtype != q.dtype or t.device != q.device or not t.isfinite().all() for t in (q, k, v)
    ):
        raise ValueError("expected finite float32 or float64 inputs of matching type and device")
    if allowed is not None and (allowed.shape != (len(q), len(k)) or
                                allowed.dtype != torch.bool or allowed.device != q.device):
        raise ValueError("expected boolean mask of shape N x M on the input device")
    return _Tiled.apply(q, k, v, allowed, prefix, rows, cols)

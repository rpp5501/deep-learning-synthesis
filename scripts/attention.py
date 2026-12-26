"""One unbatched attention head. Tokens are rows except in column_head."""
from math import log, sqrt

import torch


def example():
    x = torch.tensor([[1., 0.], [0., 1.], [1., 1.]], dtype=torch.float64)
    q = x
    k = (sqrt(2) * log(2)) * x
    v = x @ x.new_tensor([[2.], [4.]])
    return q, k, v


def head(q, k, v, allowed=None):
    """Rows of allowed are queries. True permits access to that key."""
    if any(t.ndim != 2 or 0 in t.shape for t in (q, k, v)):
        raise ValueError("expected three nonempty matrices")
    if q.shape[1] != k.shape[1] or k.shape[0] != v.shape[0]:
        raise ValueError("incompatible feature or source lengths")
    scores = q @ k.T / sqrt(q.shape[-1])
    if allowed is not None:
        if allowed.shape != scores.shape or allowed.dtype != torch.bool:
            raise ValueError("expected a Boolean query-by-key mask")
        if not allowed.any(dim=1).all():
            raise ValueError("each query needs at least one key")
        scores = scores.masked_fill(~allowed, -torch.inf)
    weights = scores.softmax(dim=1)
    return weights, weights @ v


def column_head(q, k, v):
    """Column convention for already projected inputs, without masking."""
    scores = k.T @ q / sqrt(q.shape[0])
    return v @ scores.softmax(dim=0)


def trajectory(x, steps, horizon=1.):
    """Euler steps for dx/dt = softmax(xx^T / sqrt(d)) x."""
    if steps < 1:
        raise ValueError("steps must be positive")
    dt = horizon / steps
    states = [x]
    for _ in range(steps):
        velocity = head(x, x, x)[1]
        x = x + dt * velocity
        states.append(x)
    return torch.stack(states)

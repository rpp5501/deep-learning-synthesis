"""CPU references for a latent KV cache and causal feature attention.

Use matching float32 or float64 inputs with representable intermediates.
"""
from math import sqrt

import torch


def _check_inputs(*tensors):
    first = tensors[0]
    if first.dtype not in (torch.float32, torch.float64) or any(
        t.dtype != first.dtype or t.device != first.device or not t.isfinite().all()
        for t in tensors
    ):
        raise ValueError("expected finite float32 or float64 inputs of matching type and device")


def _check_latent(q, latent, key_up, value_up, prefix):
    if any(t.ndim != ndim or 0 in t.shape for t, ndim in
           ((q, 3), (latent, 2), (key_up, 3), (value_up, 3))):
        raise ValueError("expected nonempty q, latent, key_up and value_up tensors")
    heads, rows, width = q.shape
    records, latent_width = latent.shape
    if key_up.shape != (heads, latent_width, width) or value_up.shape[:2] != (heads, latent_width):
        raise ValueError("incompatible latent projections")
    if prefix is not None and (type(prefix) is not int or prefix < 0 or records != prefix + rows):
        raise ValueError("expected M = prefix + N")
    _check_inputs(q, latent, key_up, value_up)


def _latent_weights(products, width, prefix):
    scores = products / sqrt(width)
    if not scores.isfinite().all():
        raise ValueError("nonfinite score before masking")
    if prefix is not None:
        allowed = torch.ones(scores.shape[-2:], dtype=torch.bool, device=scores.device).tril(prefix)
        scores = scores.masked_fill(~allowed, -torch.inf)
    return scores.softmax(dim=-1)


def latent_kv_expanded(q, latent, key_up, value_up, *, prefix=None):
    """Expand per-head keys and values from the latent rows before reading.

    Shapes are [H,N,d_k], [M,r], [H,r,d_k] and [H,r,d_v].
    The output has shape [H,N,d_v]. With prefix=P, query i sees j <= P+i
    and M=P+N. By default all keys are visible. Inputs have no position branch.
    """
    _check_latent(q, latent, key_up, value_up, prefix)
    keys = latent @ key_up
    values = latent @ value_up
    weights = _latent_weights(q @ keys.transpose(-1, -2), q.size(-1), prefix)
    return weights @ values


def latent_kv_absorbed(q, latent, key_up, value_up, *, prefix=None):
    """Read the same linear latent cache without expanding keys or values.

    Use the shapes and visibility rule of latent_kv_expanded. Scores still
    use the original key width d_k in the scale, even when r differs.
    """
    _check_latent(q, latent, key_up, value_up, prefix)
    latent_queries = q @ key_up.transpose(-1, -2)
    weights = _latent_weights(latent_queries @ latent.T, q.size(-1), prefix)
    return (weights @ latent) @ value_up


def taylor_positive_features(x, degree):
    """Append features x**j / sqrt(j!) for j=0,...,degree to nonnegative scalars.

    The feature dot product is the degree-truncated Taylor series for
    exp(q*k). The constant feature supplies positive mass at x=0.
    """
    _check_inputs(x)
    if type(degree) is not int or degree < 0:
        raise ValueError("degree must be a nonnegative integer")
    if (x < 0).any():
        raise ValueError("Taylor features require nonnegative scalars")
    terms = [x.pow(0)]
    for j in range(1, degree + 1):
        terms.append(terms[-1] * (x / sqrt(j)))
    features = torch.stack(terms, dim=-1)
    if not features.isfinite().all():
        raise ValueError("nonfinite Taylor feature")
    return features


def _check_features(q_features, k_features, v):
    if any(t.ndim != 2 or 0 in t.shape for t in (q_features, k_features, v)):
        raise ValueError("expected nonempty feature and value matrices")
    if q_features.shape != k_features.shape or len(q_features) != len(v):
        raise ValueError("expected matching [N,R] feature matrices and [N,d_v] values")
    _check_inputs(q_features, k_features, v)
    if (q_features < 0).any() or (k_features < 0).any():
        raise ValueError("expected nonnegative features")


def _normalize_read(numerator, mass):
    if not mass.isfinite().all() or (mass <= 0).any():
        raise ValueError("each causal feature row needs finite positive mass")
    if not numerator.isfinite().all():
        raise ValueError("nonfinite feature-weighted sum")
    return numerator / mass


def causal_linear_attention(q_features, k_features, v):
    """Read a causal prefix from two feature sums, including the current row.

    The nonnegative query and key features have shape [N,R], and values
    have shape [N,d_v]. Each query must score positive total visible mass.
    This batched reference keeps all prefixes of the two running sums.
    """
    _check_features(q_features, k_features, v)
    key_sum = k_features.cumsum(dim=0)
    key_value_sum = (k_features.unsqueeze(-1) * v.unsqueeze(1)).cumsum(dim=0)
    numerator = (q_features.unsqueeze(1) @ key_value_sum).squeeze(1)
    mass = (q_features * key_sum).sum(dim=-1, keepdim=True)
    return _normalize_read(numerator, mass)


def causal_feature_attention_explicit(q_features, k_features, v):
    """Form the pairwise feature kernel to check the prefix-sum read."""
    _check_features(q_features, k_features, v)
    weights = (q_features @ k_features.T).tril()
    return _normalize_read(weights @ v, weights.sum(dim=-1, keepdim=True))

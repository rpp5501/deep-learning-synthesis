"""Check matched training and the axes of the rescaling experiment."""

import pytest
import torch
from torch.nn import functional as F

from scripts.rescaling import example, fit_affine, normalize


close = torch.testing.assert_close


def test_exact_population_normalization():
    # Training-mode BatchNorm requires positive epsilon on newer PyTorch.
    # Check the unstabilized mathematical limit using population moments.
    x = example()
    for axis in (0, 1):
        std, mean = torch.std_mean(x, dim=axis, correction=0, keepdim=True)
        close(normalize(x, axis=axis, eps=0.0), (x - mean) / std,
              rtol=1e-12, atol=1e-12)


@pytest.mark.parametrize("eps", [1e-5, 0.25])
def test_population_normalization_matches_pytorch(eps):
    x = example()
    assert x.device.type == "cpu" and x.dtype == torch.float64
    close(normalize(x, axis=0, eps=eps), F.batch_norm(x, None, None, training=True, eps=eps))
    close(normalize(x, axis=1, eps=eps), F.layer_norm(x, (3,), eps=eps))


def test_invariances_follow_the_normalization_axes():
    x = example()
    one_row = x.clone()
    one_row[0] *= 2
    columns_centered = x - x.mean(dim=0, keepdim=True)
    rows_centered = x - x.mean(dim=1, keepdim=True)

    for axis, invisible, visible in (
        (0, (2 * x, columns_centered), (one_row, rows_centered)),
        (1, (2 * x, one_row, rows_centered), (columns_centered,)),
    ):
        z = normalize(x, axis=axis)
        base = fit_affine(z, x)
        for changed in invisible:
            altered = normalize(changed, axis=axis)
            close(altered, z, rtol=1e-12, atol=1e-12)
            close(fit_affine(altered, x), base, rtol=1e-12, atol=1e-12)
        for changed in visible:
            fit = fit_affine(normalize(changed, axis=axis), x)
            assert (fit.gain - base.gain).abs().max() > 0.1

    # Batch statistics can move predictions at examples whose inputs never changed.
    assert (normalize(one_row, axis=0)[1:] - normalize(x, axis=0)[1:]).abs().max() > 0.1


@pytest.mark.parametrize("axis", [0, 1])
def test_fixed_epsilon_and_joint_rescaling(axis):
    x = example()
    base = normalize(x, axis=axis, eps=0.25)
    fixed = normalize(2 * x, axis=axis, eps=0.25)
    matched = normalize(2 * x, axis=axis, eps=1.0)
    assert (fixed - base).abs().max() > 0.01
    assert (fit_affine(fixed, x).gain - fit_affine(base, x).gain).abs().max() > 0.01
    close(matched, base, rtol=1e-12, atol=1e-12)
    close(fit_affine(matched, x), fit_affine(base, x), rtol=1e-12, atol=1e-12)


@pytest.mark.parametrize("axis", [0, 1])
def test_refitted_coefficients_match_independent_least_squares(axis):
    targets = example()
    changed = targets.clone()
    changed[0] *= 2
    z = normalize(changed, axis=axis)
    fit = fit_affine(z, targets)
    design = torch.stack((z.T, torch.ones_like(z.T)), dim=-1)
    optimum = torch.linalg.lstsq(design, targets.T.unsqueeze(-1)).solution.squeeze(-1)
    close(fit.gain, optimum[:, 0], rtol=1e-12, atol=1e-12)
    close(fit.offset, optimum[:, 1], rtol=1e-12, atol=1e-12)
    residual = (design @ optimum.unsqueeze(-1)).squeeze(-1) - targets.T
    close(fit.loss, residual.square().sum() / (2 * len(targets)), rtol=1e-12, atol=1e-12)


def test_one_update_matches_autograd():
    x = example()
    z = normalize(x, axis=1)
    gain = torch.ones_like(x[0], requires_grad=True)
    offset = torch.zeros_like(x[0], requires_grad=True)
    loss = (z * gain + offset - x).square().sum() / (2 * len(x))
    gain_grad, offset_grad = torch.autograd.grad(loss, (gain, offset))
    fit = fit_affine(z, x, steps=1, rate=0.5)
    close(fit.gain, gain.detach() - 0.5 * gain_grad)
    close(fit.offset, offset.detach() - 0.5 * offset_grad)


def test_constant_groups_need_positive_epsilon():
    x = example().new_full((4, 3), 2)
    with pytest.raises(ValueError, match="positive variance"):
        normalize(x, axis=1)
    close(normalize(x, axis=1, eps=0.25), torch.zeros_like(x))


def test_changed_features_need_not_change_the_optimal_weights():
    x = example()
    z = normalize(x, axis=1)
    shifted = normalize(x - x.mean(dim=0, keepdim=True), axis=1)
    assert not torch.allclose(shifted, z)

    targets = x[0].expand_as(x)
    for rows in (z, shifted):
        fit = fit_affine(rows, targets)
        close(fit.gain, torch.zeros_like(x[0]), rtol=0, atol=1e-12)
        close(fit.offset, x[0], rtol=0, atol=1e-12)

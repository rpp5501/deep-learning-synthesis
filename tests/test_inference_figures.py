"""Check the cache, visibility and numerical examples in the inference figures."""

from math import exp, factorial, log

import numpy as np
import pytest

from figures.inference import _group_layout, _kernel_reads, _visibility


@pytest.mark.parametrize(("groups", "routing", "size"), [
    (4, [0, 1, 2, 3], 64),
    (2, [0, 0, 1, 1], 32),
    (1, [0, 0, 0, 0], 16),
])
def test_query_routing_and_cache_size(groups, routing, size):
    group_by_head, cache_scalars = _group_layout(groups)
    np.testing.assert_array_equal(group_by_head, routing)
    assert cache_scalars == size


def test_visibility_grids_count_each_causal_pair_once():
    full, window, global_key = _visibility()
    for mask, count in zip((full, window, global_key), (36, 21, 26), strict=True):
        assert mask.shape == (8, 8)
        assert mask.dtype == bool
        assert mask.sum() == count
        assert mask.diagonal().all()
        assert not np.triu(mask, k=1).any()
    expected_window = [
        [max(0, i - 2) <= j <= i for j in range(8)]
        for i in range(8)
    ]
    np.testing.assert_array_equal(window, expected_window)
    np.testing.assert_array_equal(np.argwhere(global_key & ~window),
                                  [[i, 0] for i in range(3, 8)])


def test_kernel_curves_match_direct_scalar_normalization():
    keys = [0., log(2), log(4)]
    values = [2, 4, 6]
    queries = [0., .5, 1., 2.]
    exact, cubic, linear = _kernel_reads(queries)

    def read(weights):
        return sum(w * v for w, v in zip(weights, values, strict=True)) / sum(weights)

    np.testing.assert_allclose(exact, [read([exp(q * k) for k in keys]) for q in queries])
    for curve, degree in ((linear, 1), (cubic, 3)):
        reference = [read([sum((q * k)**n / factorial(n) for n in range(degree + 1))
                           for k in keys]) for q in queries]
        np.testing.assert_allclose(curve, reference)

    assert _kernel_reads(0) == (4, 4, 4)
    assert exact[2] == pytest.approx(34 / 7)
    assert cubic[2] == pytest.approx(4.823359156)
    assert linear[2] == pytest.approx(4.545845188)

"""Check the numerical features highlighted in the position and gating figures."""

import numpy as np
import pytest

from figures.stability import _gate_outputs, _gap_scores, _phase_values


def test_phase_heatmap_pairs_real_and_imaginary_parts():
    rates, values = _phase_values()
    expected_rates = [1, .1, .01, .001]
    np.testing.assert_allclose(rates, expected_rates)
    assert values.shape == (16, 8)
    complex_phase = np.exp(1j * np.outer(np.arange(16), expected_rates))
    np.testing.assert_allclose(values[:, ::2], complex_phase.real)
    np.testing.assert_allclose(values[:, 1::2], complex_phase.imag)
    np.testing.assert_allclose(values[-1, -2:], [.99989, .01500], atol=5e-6)


def test_stretch_moves_scores_within_the_trained_gaps():
    original, stretched = _gap_scores(np.arange(9))
    half_sqrt_two = np.sqrt(.5)
    np.testing.assert_allclose(original, [1, 0, -1, 0, 1, 0, -1, 0, 1], atol=1e-14)
    np.testing.assert_allclose(
        stretched, [1, half_sqrt_two, 0, -half_sqrt_two, -1, -half_sqrt_two, 0,
                    half_sqrt_two, 1], atol=1e-14,
    )


def test_gate_value_reverses_the_negative_input_output():
    relu, positive_gate, negative_gate = _gate_outputs(np.array([-1., 0., 1.]))
    np.testing.assert_array_equal(relu, [0, 0, 1])
    assert positive_gate[0] == pytest.approx(-.2689414213699951)
    assert positive_gate[1] == 0
    assert positive_gate[2] == pytest.approx(.7310585786300049)
    np.testing.assert_array_equal(negative_gate, -positive_gate)

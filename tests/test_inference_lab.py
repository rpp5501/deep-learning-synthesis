"""The hand examples and independent references in the inference lab."""
import pytest

from scripts.run_lab import run


def test_inference_lab_separates_reuse_from_model_changes():
    lab = run("09-inference.ipynb")
    results = lab["counts"]
    assert {key: row[0] for key, row in results.items()} == {
        (2, 2): 1024, (2, 1): 512, (4, 4): 1024, (4, 2): 512, (4, 1): 256
    }
    for (heads, groups), (_, cache_error, conversion) in results.items():
        assert cache_error < 1e-10
        if heads == groups:
            assert conversion == 0
        else:
            assert conversion > .1
    assert results[2, 1][2] == pytest.approx(.281, abs=.0005)
    assert lab["answers"].flatten().tolist() == pytest.approx([34/7, 22/7])
    assert lab["pair_counts"] == [36, 21, 26]
    assert lab["polynomial"] == pytest.approx(
        {0: 4., 1: 4.546, 3: 4.823, 16: 34/7}, abs=.0005
    )
    assert lab["collision_gap"].tolist() == pytest.approx([1/7, 1/7])

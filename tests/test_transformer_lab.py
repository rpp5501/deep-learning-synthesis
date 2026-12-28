import pytest

from scripts.run_lab import run


def test_working_decoder_reproduces_chapter():
    lab = run("07-transformer.ipynb")
    history = lab["history"]
    for step, train, held in [(0, 1.067, 1.104), (10, .428, 1.268),
                              (40, .413, 2.056), (120, .412, 2.283)]:
        assert history[step][:2] == pytest.approx((train, held), abs=5e-4)
    assert lab["delta"][0, 0, 1].item() == pytest.approx(.543, abs=5e-4)
    assert lab["wrong"][0, 0].argmax().item() == lab["full"][0, 2].argmax().item() == 2
    assert lab["diff"][2].item() == pytest.approx(.109, abs=5e-4)
    assert lab["stale_error"] == pytest.approx(.160, abs=5e-4)

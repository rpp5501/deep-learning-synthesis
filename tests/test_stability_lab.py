import pytest

from scripts.run_lab import run


def test_stability_lab_reproduces_the_split_diagnosis():
    lab = run("08-stability.ipynb")
    assert lab["shifts"]["additive"] == pytest.approx(.569, abs=.0005)
    assert lab["shifts"]["rotary"] < 1e-12
    assert lab["changes"] == pytest.approx(
        {"order": .172, "norm": .692, "qk_scale": .043, "gate": .223}, abs=.0005
    )
    costs = lab["costs"]
    for factor, expected, short in [(1, 2.173, .367), (2, .646, .421)]:
        assert costs("go go home", factor).mean().item() == pytest.approx(expected, abs=.0005)
        assert costs("go go", factor).mean().item() == pytest.approx(short, abs=.0005)
    old, new = lab["original"], lab["stretched"]
    assert len(old) == len(new) == 10
    assert old.mean() > new.mean()
    assert old[3:].mean() < new[3:].mean()
    assert (old[:3].sum().item(), new[:3].sum().item()) == pytest.approx(
        (9.593, 3.343), abs=.0005
    )

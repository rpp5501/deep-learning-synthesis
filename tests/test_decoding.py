import pytest
import torch
from torch.nn import functional as F
from scripts.run_lab import run


@pytest.fixture(scope="module")
def lab():
    return run("04-decoding.ipynb")


@pytest.mark.parametrize("groups", [1, 2, 4])
@pytest.mark.parametrize("counts", [(1,)*7, (3, 1, 3), (7,)])
def test_chunked_readout(lab, groups, counts):
    g = torch.Generator().manual_seed(87)
    q, k, v = [torch.randn(2, h, 7, d, generator=g, dtype=torch.float64)
               for h, d in ((4, 6), (groups, 6), (groups, 3))]
    # Use complex multiplication as an independent rotation reference.
    def rotate(x):
        t = torch.arange(7, dtype=x.dtype)[:, None]
        rates = x.new_tensor([1., 10000**(-1/3), 10000**(-2/3)])
        z = torch.view_as_complex(x.unflatten(-1, (3, 2)))
        return torch.view_as_real(z * torch.exp(1j * t * rates)).flatten(-2)

    ref = F.scaled_dot_product_attention(rotate(q), rotate(k).repeat_interleave(4//groups,1),
                                         v.repeat_interleave(4//groups,1), is_causal=True)
    cache, start = None, 0
    for count in counts:
        end = start + count
        out, cache = lab["append"](q[:,:,start:end], k[:,:,start:end], v[:,:,start:end], cache)
        torch.testing.assert_close(out, ref[:,:,start:end])
        torch.testing.assert_close(cache[0], rotate(k)[:,:,:end])
        torch.testing.assert_close(cache[1], v[:,:,:end])
        start = end


def test_bad_inputs(lab):
    with pytest.raises(ValueError, match="even"):
        lab["rotate"](torch.zeros(1, 1, 5, 3))
    with pytest.raises(ValueError, match="group"):
        lab["append"](lab["Q"][:,:3], lab["K"], lab["V"])
    with pytest.raises(ValueError, match="cache"):
        lab["append"](lab["Q"], lab["K"], lab["V"], lab["final_cache"])


def test_prefix_convention(lab):
    args = [lab[k][:,:,2:] for k in ("q", "k", "v")]
    read, saved = lab["append"](*args, cache=lab["cache"])
    torch.testing.assert_close(read, lab["last"])
    assert saved.rate == lab["cache"].rate
    with pytest.raises(ValueError, match="rate"):
        lab["append"](*args, cache=lab["cache"], rate=1.)


def test_deep_reuse(lab):
    tokens = lab["tokens"]
    stack = lab["stack"]
    full, _ = stack(tokens, dense=True)
    states = None
    for i in range(tokens.size(2)):
        out, states = stack(tokens[:,:,i:i+1], states)
        torch.testing.assert_close(out, full[:,:,i:i+1])

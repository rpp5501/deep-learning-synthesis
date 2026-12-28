"""A small pre-LN causal Transformer with an append-only KV cache."""

from math import log, sqrt
from operator import index

import torch
from torch import Tensor, nn

from scripts.predictions import CLASSES, GO, HOME, PAD, START, WORDS


KVCache = tuple[tuple[Tensor, Tensor], ...]
EPS = 1e-5


def visible(prefix: int, chunk: int) -> Tensor:
    """Return the Boolean [C,P+C] mask for P saved positions and C new queries."""
    prefix, chunk = index(prefix), index(chunk)
    if prefix < 0 or chunk < 0:
        raise ValueError("prefix and chunk lengths must be nonnegative")
    queries = torch.arange(prefix, prefix + chunk, device="cpu")
    keys = torch.arange(prefix + chunk, device="cpu")
    return keys <= queries[:, None]


def cache_bytes(cache: KVCache) -> int:
    """Count the bytes in the key and value tensor elements."""
    return sum(tensor.numel() * tensor.element_size() for pair in cache for tensor in pair)


class _Block(nn.Module):
    def __init__(self, width: int, heads: int, hidden: int):
        super().__init__()
        self.heads = heads
        self.head_dim = width // heads
        options = {"device": "cpu", "dtype": torch.float64}
        self.ln1 = nn.LayerNorm(width, eps=EPS, **options)
        self.q = nn.Linear(width, width, bias=False, **options)
        self.k = nn.Linear(width, width, bias=False, **options)
        self.v = nn.Linear(width, width, bias=False, **options)
        self.o = nn.Linear(width, width, bias=False, **options)
        self.ln2 = nn.LayerNorm(width, eps=EPS, **options)
        self.up = nn.Linear(width, hidden, bias=False, **options)
        self.down = nn.Linear(hidden, width, bias=False, **options)

    def _heads(self, rows: Tensor) -> Tensor:
        batch, length, _ = rows.shape
        return rows.reshape(batch, length, self.heads, self.head_dim).transpose(1, 2)

    def forward(
        self, state: Tensor, allowed: Tensor, past: tuple[Tensor, Tensor] | None
    ) -> tuple[Tensor, tuple[Tensor, Tensor]]:
        normalized = self.ln1(state)
        q = self._heads(self.q(normalized))
        k = self._heads(self.k(normalized))
        v = self._heads(self.v(normalized))
        if past is not None:
            k = torch.cat((past[0], k), dim=2)
            v = torch.cat((past[1], v), dim=2)

        scores = q @ k.transpose(-2, -1) / sqrt(self.head_dim)
        weights = scores.masked_fill(~allowed, -torch.inf).softmax(dim=-1)
        read = (weights @ v).transpose(1, 2).reshape_as(state)
        state = state + self.o(read)
        state = state + self.down(self.up(self.ln2(state)).relu())
        return state, (k, v)


class Transformer(nn.Module):
    """Learned token and position embeddings, pre-LN blocks and a three-class readout."""

    def __init__(
        self, width: int = 8, heads: int = 2, layers: int = 2, hidden: int = 16,
        capacity: int = 8, seed: int = 0
    ):
        super().__init__()
        if min(width, heads, layers, hidden, capacity) < 1:
            raise ValueError("width, heads, layers, hidden and capacity must be positive")
        if width % heads:
            raise ValueError("width must be divisible by the number of heads")
        self.heads = heads
        self.head_dim = width // heads
        options = {"device": "cpu", "dtype": torch.float64}
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(seed)
            self.tokens = nn.Embedding(len(WORDS), width, padding_idx=PAD, **options)
            self.positions = nn.Embedding(capacity, width, **options)
            self.blocks = nn.ModuleList(_Block(width, heads, hidden) for _ in range(layers))
            self.norm = nn.LayerNorm(width, eps=EPS, **options)
            self.readout = nn.Linear(width, CLASSES, bias=False, **options)

    def _validate_ids(self, x: Tensor) -> None:
        if not isinstance(x, Tensor) or x.ndim != 2 or 0 in x.shape:
            raise ValueError("expected nonempty input IDs [B,T]")
        if x.dtype not in (torch.int32, torch.int64) or x.device != self.tokens.weight.device:
            raise ValueError("input IDs must be integers on the model device")
        if ((x < 0) | (x >= self.tokens.num_embeddings)).any():
            raise ValueError("input ID is outside the vocabulary")

    def _run(
        self, x: Tensor, start: int, valid: Tensor | None, cache: KVCache | None,
        *, broken: bool = False
    ) -> tuple[Tensor, KVCache]:
        chunk = x.shape[1]
        end = start + chunk
        if end > self.positions.num_embeddings:
            raise ValueError("sequence exceeds positional capacity")
        if broken:
            # Keep the position embeddings correct and isolate the mask error.
            allowed = torch.ones((chunk, end), dtype=torch.bool, device=x.device).tril()
        else:
            allowed = visible(start, chunk).to(x.device)
        if valid is not None:
            allowed = allowed & valid[:, None, None, :]

        positions = torch.arange(start, end, device=x.device)
        state = self.tokens(x) + self.positions(positions)
        updated = []
        for index, block in enumerate(self.blocks):
            past = None if cache is None else cache[index]
            state, pair = block(state, allowed, past)
            updated.append(pair)
        return self.readout(self.norm(state)), tuple(updated)

    def forward(self, x: Tensor, valid: Tensor | None = None) -> Tensor:
        """Return [B,T,3] logits, masking keys where valid is false."""
        self._validate_ids(x)
        if valid is None:
            valid = x != PAD
        if (
            not isinstance(valid, Tensor) or valid.shape != x.shape
            or valid.dtype != torch.bool or valid.device != x.device
        ):
            raise ValueError("expected a Boolean input mask [B,T] on the input device")
        if not valid[:, 0].all():
            raise ValueError("the first token must be visible in each sequence")
        logits, _ = self._run(x, 0, valid, cache=None)
        return logits

    def _cache_prefix(self, x: Tensor, cache: KVCache | None) -> int:
        if cache is None:
            return 0
        if not isinstance(cache, tuple) or len(cache) != len(self.blocks):
            raise ValueError("expected one key-value pair per block")
        prefix = 0
        for layer, pair in enumerate(cache):
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise ValueError("expected a key-value pair for each block")
            k, v = pair
            if not isinstance(k, Tensor) or not isinstance(v, Tensor) or k.ndim != 4:
                raise ValueError("expected key and value tensors [B,H,P,d]")
            if layer == 0:
                prefix = k.shape[2]
            shape = (x.shape[0], self.heads, prefix, self.head_dim)
            if k.shape != shape or v.shape != shape:
                raise ValueError("all cached keys and values must share shape [B,H,P,d]")
            if any(t.device != x.device or t.dtype != self.tokens.weight.dtype for t in pair):
                raise ValueError("cached keys and values must match the model device and dtype")
        return prefix

    @torch.no_grad()
    def append(
        self, x: Tensor, cache: KVCache | None = None, *, broken: bool = False
    ) -> tuple[Tensor, KVCache]:
        """Run inference on an unpadded [B,C] chunk and extend each layer's cache."""
        self._validate_ids(x)
        if (x == PAD).any():
            raise ValueError("append expects unpadded input IDs")
        prefix = self._cache_prefix(x, cache)
        return self._run(x, prefix, valid=None, cache=cache, broken=broken)


@torch.no_grad()
def fixed_model() -> Transformer:
    """Set up the one-block example whose second token reads both heads by hand."""
    model = Transformer(width=4, heads=2, layers=1, hidden=8)
    tokens = model.tokens.weight
    tokens.zero_()
    tokens[[START, GO, HOME]] = tokens.new_tensor([
        [1, -1, 1, -1],
        [1, 1, -1, -1],
        [-1, 1, -1, 1],
    ])
    model.positions.weight.zero_()

    block = model.blocks[0]
    identity = torch.eye(4, device=tokens.device, dtype=tokens.dtype)
    for projection in (block.k, block.v, block.o):
        projection.weight.copy_(identity)
    block.q.weight.zero_()
    block.q.weight.diagonal()[:2].fill_((1 + EPS) * log(3) / sqrt(2))
    for projection in (block.up, block.down):
        projection.weight.zero_()
        projection.weight[0, 0] = 1
    model.readout.weight.copy_(identity[:CLASSES])
    return model

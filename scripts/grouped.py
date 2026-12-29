"""Group the key and value heads of a frozen M4 decoder for CPU inference."""

from copy import deepcopy
from math import sqrt
from operator import index

import torch
from torch import Tensor, nn

from scripts.predictions import PAD
from scripts.transformer import KVCache, Transformer, _Block


class _GroupedBlock(nn.Module):
    def __init__(self, block: _Block, groups: int):
        super().__init__()
        self.block = block
        self.groups = groups
        self.per_group = block.heads // groups
        self.head_dim = block.head_dim
        for projection in (block.k, block.v):
            width = projection.in_features
            by_head = projection.weight.reshape(block.heads, self.head_dim, width)
            kept = by_head[::self.per_group].reshape(groups * self.head_dim, width).clone()
            projection.weight = nn.Parameter(kept, requires_grad=False)
            projection.out_features = groups * self.head_dim

    def forward(
        self, state: Tensor, allowed: Tensor, past: tuple[Tensor, Tensor] | None,
    ) -> tuple[Tensor, tuple[Tensor, Tensor]]:
        block = self.block
        batch, chunk, _ = state.shape
        normalized = block.ln1(state)
        q = block.q(normalized).reshape(batch, chunk, self.groups, self.per_group, self.head_dim)
        q = q.permute(0, 2, 3, 1, 4)
        kv_shape = (batch, chunk, self.groups, self.head_dim)
        k = block.k(normalized).reshape(kv_shape).transpose(1, 2)
        v = block.v(normalized).reshape(kv_shape).transpose(1, 2)
        if past is not None:
            k = torch.cat((past[0], k), dim=2)
            v = torch.cat((past[1], v), dim=2)

        # One matrix multiply per group uses all (head, query position) rows.
        scores = q.flatten(2, 3) @ k.transpose(-2, -1) / sqrt(self.head_dim)
        scores = scores.reshape(batch, self.groups, self.per_group, chunk, k.shape[2])
        weights = scores.masked_fill(~allowed, -torch.inf).softmax(dim=-1)
        read = weights.flatten(2, 3) @ v
        read = read.reshape(batch, block.heads, chunk, self.head_dim)
        state = state + block.o(read.transpose(1, 2).reshape_as(state))
        state = state + block.down(block.up(block.ln2(state)).relu())
        return state, (k, v)


class GroupedDecoder:
    """Keep H queries and share each of G key/value projections within H/G heads.

    Snapshot the CPU model and take the first K/V projection of each contiguous
    group. Use a fresh cache for each model and grouping.
    """

    def __init__(self, model: Transformer, groups: int):
        if not isinstance(model, Transformer) or model.tokens.weight.device.type != "cpu":
            raise ValueError("expected a CPU M4 Transformer")
        try:
            count = index(groups)
        except TypeError as exc:
            raise ValueError("groups must be a positive integer divisor of the head count") from exc
        if isinstance(groups, bool) or count < 1 or model.heads % count:
            raise ValueError("groups must be a positive integer divisor of the head count")
        self.heads = model.heads
        self.groups = count
        self.head_dim = model.head_dim
        self._model = deepcopy(model).requires_grad_(False)
        self._model.blocks = nn.ModuleList(_GroupedBlock(block, count) for block in self._model.blocks)
        self._model.eval()

    def _cache_prefix(self, x: Tensor, cache: KVCache | None) -> int:
        if cache is None:
            return 0
        if not isinstance(cache, tuple) or len(cache) != len(self._model.blocks):
            raise ValueError("expected one key-value pair per block")
        prefix = 0
        for layer, pair in enumerate(cache):
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise ValueError("expected a key-value pair for each block")
            k, v = pair
            if not isinstance(k, Tensor) or not isinstance(v, Tensor) or k.ndim != 4:
                raise ValueError("expected key and value tensors [B,G,P,d]")
            if layer == 0:
                prefix = k.shape[2]
            shape = (x.shape[0], self.groups, prefix, self.head_dim)
            if k.shape != shape or v.shape != shape:
                raise ValueError("all cached keys and values must share shape [B,G,P,d]")
            if any(t.device != x.device or t.dtype != self._model.tokens.weight.dtype for t in pair):
                raise ValueError("cached keys and values must match the model device and dtype")
        return prefix

    @torch.no_grad()
    def append(self, x: Tensor, cache: KVCache | None = None) -> tuple[Tensor, KVCache]:
        """Return [B,C,3] logits and extend each [B,G,P,d] cache with C unpadded IDs."""
        self._model._validate_ids(x)
        if (x == PAD).any():
            raise ValueError("append expects unpadded input IDs")
        prefix = self._cache_prefix(x, cache)
        return self._model._run(x, prefix, valid=None, cache=cache)

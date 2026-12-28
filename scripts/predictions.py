"""The token-to-prediction lab's shared corpus and CPU models."""

from collections.abc import Callable, Iterable, Sequence
from math import sqrt
from typing import NamedTuple

import torch
from torch import Tensor, nn
from torch.nn import functional as F


PAD, START, UNK, GO, HOME, STOP = range(6)
TRAIN = ("go go", "go", "go home")
HELD = ("go go home",)
WORDS = ("<pad>", "<start>", "?", "go", "home", "<stop>")
CONTENT_IDS = {"go": GO, "home": HOME}
CLASSES = STOP - GO + 1


def encode(text: str) -> list[int]:
    """Split on whitespace. Words outside the content vocabulary become UNK."""
    return [CONTENT_IDS.get(word, UNK) for word in text.split()]


def decode(ids: Iterable[int]) -> str:
    """Render IDs with one space between tokens, using '?' for UNK."""
    words = dict(enumerate(WORDS))
    return " ".join(words[int(token)] for token in ids)


def batch(texts: Iterable[str]) -> tuple[Tensor, Tensor, Tensor]:
    """Return shifted input IDs, target IDs and the Boolean scoring mask [B,T]."""
    content = [encode(text) for text in texts]
    if not content:
        raise ValueError("a batch needs at least one text")
    if any(UNK in row for row in content):
        raise ValueError("UNK cannot be a target in this three-class vocabulary")

    lengths = torch.tensor([len(row) + 1 for row in content])
    length = int(lengths.max())
    x = torch.full((len(content), length), PAD)
    y = torch.full_like(x, PAD)
    for i, row in enumerate(content):
        x[i, :len(row) + 1] = torch.tensor([START, *row])
        y[i, :len(row) + 1] = torch.tensor([*row, STOP])
    valid = torch.arange(length) < lengths[:, None]
    return x, y, valid


def bigram(texts: Iterable[str]) -> Tensor:
    """Fit unsmoothed p(next | current), leaving unobserved rows equal to zero."""
    x, y, valid = batch(texts)
    transitions = CLASSES * x[valid] + y[valid] - GO
    counts = torch.bincount(transitions, minlength=len(WORDS) * CLASSES)
    counts = counts.reshape(len(WORDS), CLASSES).to(torch.float64)
    totals = counts.sum(dim=-1, keepdim=True)
    return counts / totals.clamp_min(1)


def bigram_nll(table: Tensor, texts: Iterable[str]) -> float:
    """Average token NLL in nats, including STOP. A zero-probability event costs inf."""
    x, y, valid = batch(texts)
    return float(-table[x[valid], y[valid] - GO].log().mean())


def nll(logits: Tensor, y: Tensor, valid: Tensor) -> Tensor:
    """Average cross-entropy over the scored target IDs, including STOP."""
    if not valid.any():
        raise ValueError("at least one target must be scored")
    return F.cross_entropy(logits[valid], y[valid] - GO)


class KVCache(NamedTuple):
    keys: Tensor
    values: Tensor


class TinyDecoder(nn.Module):
    """One causal attention head, a residual and a vocabulary readout."""

    def __init__(self, width: int = 8, max_length: int = 16, seed: int = 0):
        super().__init__()
        if width < 1 or max_length < 1:
            raise ValueError("width and positional capacity must be positive")
        options = {"device": "cpu", "dtype": torch.float64}
        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(seed)
            self.tokens = nn.Embedding(len(WORDS), width, padding_idx=PAD, **options)
            self.positions = nn.Embedding(max_length, width, **options)
            self.query = nn.Linear(width, width, bias=False, **options)
            self.key = nn.Linear(width, width, bias=False, **options)
            self.value = nn.Linear(width, width, bias=False, **options)
            self.output = nn.Linear(width, CLASSES, **options)

    def _project(self, x: Tensor, start: int) -> tuple[Tensor, Tensor, Tensor, Tensor]:
        end = start + x.shape[1]
        if end > self.positions.num_embeddings:
            raise ValueError("sequence exceeds positional capacity")
        positions = torch.arange(start, end, device=x.device)
        state = self.tokens(x) + self.positions(positions)
        return state, self.query(state), self.key(state), self.value(state)

    def _logits(
        self, state: Tensor, q: Tensor, k: Tensor, v: Tensor, visible: Tensor | None = None
    ) -> Tensor:
        scores = q @ k.transpose(-2, -1) / sqrt(q.shape[-1])
        if visible is not None:
            scores = scores.masked_fill(~visible, -torch.inf)
        read = scores.softmax(dim=-1) @ v
        return self.output(state + read)

    def forward(
        self, x: Tensor, valid: Tensor | None = None, *, causal: bool = True
    ) -> Tensor:
        """Return [B,T,3] logits. The key mask is true at visible input positions."""
        if x.ndim != 2 or 0 in x.shape:
            raise ValueError("expected nonempty input IDs [B,T]")
        if valid is None:
            valid = x != PAD
        if valid.shape != x.shape or valid.dtype != torch.bool:
            raise ValueError("expected a Boolean input mask [B,T]")
        if not valid[:, 0].all():
            raise ValueError("the first token must be visible in each sequence")
        state, q, k, v = self._project(x, start=0)
        visible = valid[:, None, :]
        if causal:
            positions = torch.arange(x.shape[1], device=x.device)
            visible = visible & (positions[:, None] >= positions)
        return self._logits(state, q, k, v, visible)

    @torch.no_grad()
    def step(self, x: Tensor, cache: KVCache | None = None) -> tuple[Tensor, KVCache]:
        """Append one unpadded token per row and return its logits and updated KV."""
        if x.ndim != 1 or x.numel() == 0 or (x == PAD).any():
            raise ValueError("expected one unpadded input ID per batch row")
        start = 0 if cache is None else cache.keys.shape[1]
        state, q, k, v = self._project(x[:, None], start)
        if cache is not None:
            k = torch.cat((cache.keys, k), dim=1)
            v = torch.cat((cache.values, v), dim=1)
        return self._logits(state, q, k, v)[:, 0, :], KVCache(k, v)


def fit_decoder(texts: Iterable[str], *, steps: int = 120, seed: int = 0) -> TinyDecoder:
    """Fit the supplied texts with full-batch Adam at learning rate 0.03."""
    if steps < 0:
        raise ValueError("training steps must be nonnegative")
    x, y, valid = batch(texts)
    model = TinyDecoder(seed=seed)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.03)
    for _ in range(steps):
        optimizer.zero_grad()
        nll(model(x, valid), y, valid).backward()
        optimizer.step()
    return model.eval()


@torch.no_grad()
def decoder_nll(model: TinyDecoder, texts: Iterable[str]) -> float:
    """Evaluate the same mean token loss used for the count model."""
    x, y, valid = batch(texts)
    return float(nll(model(x, valid), y, valid))


def two_step_tree() -> list[tuple[str, float]]:
    """Enumerate the terminal paths under the chapter's fixed probabilities."""
    rows = {"": (0.6, 0.4), "A": (0.55, 0.45), "B": (0.9, 0.1)}
    return [
        (first + second, first_prob * second_prob)
        for first, first_prob in zip("AB", rows[""])
        for second, second_prob in zip("AB", rows[first])
    ]


@torch.no_grad()
def sample(
    next_probs: Callable[[Sequence[int]], Tensor | Sequence[float]],
    *,
    seed: int = 0,
    max_tokens: int = 8,
) -> tuple[list[int], bool]:
    """Draw from p(next | prefix); return content IDs and a truncation flag."""
    if max_tokens < 0:
        raise ValueError("max_tokens must be nonnegative")
    rng = torch.Generator(device="cpu").manual_seed(seed)
    prefix = [START]
    for _ in range(max_tokens):
        probs = torch.as_tensor(next_probs(tuple(prefix)), dtype=torch.float64, device="cpu")
        if probs.shape != (CLASSES,) or (probs < 0).any() or not torch.isclose(
            probs.sum(), probs.new_tensor(1.)
        ):
            raise ValueError("sampling needs a normalized probability row for this prefix")
        token = GO + int(torch.multinomial(probs, 1, generator=rng))
        if token == STOP:
            return prefix[1:], False
        prefix.append(token)
    return prefix[1:], True

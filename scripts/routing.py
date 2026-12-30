"""Two CPU experts. Input order breaks capacity ties unless priorities are supplied."""
from dataclasses import dataclass

import torch
from torch import nn


@dataclass
class Dispatch:
    output: torch.Tensor
    probability: torch.Tensor
    choice: torch.Tensor
    served: torch.Tensor
    requested: torch.Tensor
    accepted: torch.Tensor
    balance: torch.Tensor


class TwoExperts(nn.Module):
    """The eight trainable scalars of the four-token example, in double precision."""

    def __init__(self):
        super().__init__()
        self.router = nn.Linear(1, 2, dtype=torch.float64)
        self.experts = nn.ModuleList([
            nn.Sequential(nn.Linear(1, 1, bias=False, dtype=torch.float64),
                          nn.ReLU(), nn.Linear(1, 1, bias=False, dtype=torch.float64))
            for _ in range(2)])
        with torch.no_grad():
            self.router.weight[:, 0] = torch.tensor([-1., 0.])
            self.router.bias[:] = torch.tensor([7., 0.])
            for index, expert in enumerate(self.experts):
                expert[0].weight.fill_(1)
                expert[2].weight.fill_(index + 1)

    def forward(self, x, capacity=2, *, retry=False, weighted=False, valid=None, priority=None):
        """Use [T,1] rows. Smaller distinct priorities go first. -1 means no route.

        None removes the cap. Padding rows neither compete nor contribute to the
        auxiliary mean. Return their inputs and define the empty penalty as zero.
        """
        if x.ndim != 2 or x.size(1) != 1:
            raise ValueError("expected [T,1]")
        n = len(x)
        if capacity is None:
            capacity = n
        if not isinstance(capacity, int) or capacity < 0:
            raise ValueError("capacity must be a nonnegative integer or None")
        if valid is None:
            valid = torch.ones(n, dtype=torch.bool)
        if valid.shape != (n,) or valid.dtype != torch.bool:
            raise ValueError("expected a Boolean vector")
        ids = torch.where(valid)[0]
        if priority is not None:
            if priority.shape != (n,) or len(priority[ids].unique()) != len(ids):
                raise ValueError("give each valid row a distinct priority")
            ids = ids[priority[ids].argsort()]
        probs = x.new_zeros(n, 2).index_copy(0, ids, self.router(x[ids]).softmax(-1))
        choice = torch.full((n,), -1, dtype=torch.long)
        choice[ids] = probs[ids].argmax(-1)
        requested = choice[ids].bincount(minlength=2)
        # Count first requests before making either admission decision.
        balance = 2 * (requested * probs.sum(0)).sum() / max(len(ids), 1)**2
        served = torch.full_like(choice, -1)
        for e in range(2):
            queue = ids[choice[ids] == e]
            served[queue[:capacity]] = e
        if retry:
            rejected = ids[served[ids] < 0]
            for e in range(2):
                free = capacity - int((served == e).sum())
                queue = rejected[choice[rejected] != e]
                served[queue[:free]] = e
        update = torch.zeros_like(x)
        for e, expert in enumerate(self.experts):
            take = torch.where(served == e)[0]
            if len(take):
                u = expert(x[take])
                if weighted:
                    u = u * probs[take, e:e+1]
                update = update.index_copy(0, take, u)
        accepted = served[served >= 0].bincount(minlength=2)
        return Dispatch(x + update, probs, choice, served, requested, accepted, balance)


def dense_reference(values, capacity, *, retry=False, weighted=False):
    """Scalar oracle for the initial weights, arrival order and unpadded inputs."""
    from math import exp
    both = [(max(0., x), 2 * max(0., x)) for x in values]
    jobs = [int(x > 7) for x in values]
    available = [len(values) if capacity is None else capacity] * 2
    result = list(values)
    pending = list(range(len(values)))
    for attempt in range(1 + int(retry)):
        waiting = []
        for i in pending:
            e = jobs[i] ^ attempt
            if available[e] == 0:
                waiting.append(i)
                continue
            available[e] -= 1
            z = (7 - values[i]) * (1 - 2*e)
            p = 1 / (1 + exp(-z)) if z >= 0 else exp(z) / (1 + exp(z))
            result[i] += both[i][e] * (p if weighted else 1)
        pending = waiting
    return result

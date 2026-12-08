"""Move tables on piece coordinates for Prism_n."""

from math import factorial

import numpy as np

from pieces import Pieces


def piece_action(P, m, table, mod):
    """Destination and orientation change of each piece position."""
    dest, delta = [], []
    for k, sts in enumerate(table):
        kind, d, o = P.where[m[sts[0]]]
        for j, s in enumerate(sts):
            assert P.where[m[s]] == (kind, d, (o + j) % mod)
        dest.append(d)
        delta.append(o)
    return dest, delta


def metric_moves(P, metric):
    """(name, sticker permutation) of each move in the metric."""
    out = []
    for f, m in P.p.moves.items():
        p = len(P.p.faces[f])
        powers = {1, p - 1} if metric == "q" else range(1, p)
        x = m
        pw = {1: m}
        for k in range(2, p):
            x = [m[i] for i in x]
            pw[k] = x
        for k in powers:
            out.append((f"{f}^{k}", pw[k]))
    return out


def rank_perm(perm):
    n = len(perm)
    r = 0
    used = [False] * n
    for i, x in enumerate(perm):
        c = sum(1 for y in range(x) if not used[y])
        r += c * factorial(n - 1 - i)
        used[x] = True
    return r


def unrank_perm(r, n):
    items = list(range(n))
    out = []
    for i in range(n):
        f = factorial(n - 1 - i)
        out.append(items.pop(r // f))
        r %= f
    return out


def perm_table(dests):
    """Table[state, move] for permutations of k pieces, where the
    state lists the piece at each position."""
    k = len(dests[0])
    size = factorial(k)
    states = np.array([unrank_perm(r, k) for r in range(size)])
    weights = np.array([factorial(k - 1 - i) for i in range(k)])
    out = np.empty((size, len(dests)), dtype=np.int32)
    for j, d in enumerate(dests):
        new = np.empty_like(states)
        new[:, d] = states
        out[:, j] = lehmer(new) @ weights
    return out


def lehmer(states):
    k = states.shape[1]
    out = np.zeros_like(states)
    for i in range(k):
        out[:, i] = (states[:, i + 1 :] < states[:, [i]]).sum(axis=1)
    return out


def orient_table(dests, deltas, mod):
    """Table[state, move] for orientations; the last position's
    value is fixed by the sum."""
    k = len(dests[0])
    size = mod ** (k - 1)
    idx = np.arange(size)
    digits = np.zeros((size, k), dtype=np.int64)
    for i in range(k - 1):
        digits[:, i] = (idx // mod ** (k - 2 - i)) % mod
    digits[:, k - 1] = (-digits[:, : k - 1].sum(axis=1)) % mod
    weights = mod ** np.arange(k - 2, -1, -1)
    out = np.empty((size, len(dests)), dtype=np.int32)
    for j, (d, o) in enumerate(zip(dests, deltas)):
        new = np.empty_like(digits)
        new[:, d] = (digits + np.array(o)) % mod
        out[:, j] = new[:, : k - 1] @ weights
    return out


def tables(n, kind, metric):
    P = Pieces(n)
    table = P.corners if kind == "c" else P.edges
    mod = 3 if kind == "c" else 2
    moves = metric_moves(P, metric)
    acts = [piece_action(P, m, table, mod) for _, m in moves]
    dests = [a[0] for a in acts]
    deltas = [a[1] for a in acts]
    names = [name for name, _ in moves]
    return names, perm_table(dests), orient_table(dests, deltas, mod)

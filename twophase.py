"""Upper bound for Rubik(Prism_3) through H = <T, B, S_i^2>.

Phase 1 reaches H by a search on the cosets G/H; phase 2 solves
an element of H with the generators of H.  Every position is then
solved in at most D1 + D2 moves.
"""

import sys
from itertools import product

import numpy as np

from coords import (
    metric_moves,
    orient_table,
    perm_table,
    piece_action,
)
from pieces import Pieces


def parity(dest):
    seen, odd = set(), 0
    for i in range(len(dest)):
        j, length = i, 0
        while j not in seen:
            seen.add(j)
            j = dest[j]
            length += 1
        if length:
            odd ^= (length - 1) & 1
    return odd


def layered_bfs(size, start, step, costs):
    """Distances from start; step(states, j) gives neighbours, and
    move j costs costs[j] (Dial's algorithm)."""
    dist = np.full(size, -1, dtype=np.int8)
    dist[start] = 0
    d, top = 0, 0
    while d <= top:
        front = np.flatnonzero(dist == d)
        for j, c in enumerate(costs):
            nb = step(front, j)
            nb = nb[(dist[nb] < 0) | (dist[nb] > d + c)]
            dist[nb] = d + c
            if len(nb):
                top = max(top, d + c)
        d += 1
    return dist


def histogram(dist):
    return np.bincount(dist[dist >= 0]).tolist()


def edge_class_table(dests, deltas, vert):
    k = len(dests[0])
    codes = np.array(list(product(range(3), repeat=k)))
    w = 3 ** np.arange(k - 1, -1, -1)
    out = np.empty((len(codes), len(dests)), dtype=np.int32)
    for j, (d, o) in enumerate(zip(dests, deltas)):
        new = np.empty_like(codes)
        moved = np.where(codes < 2, (codes + np.array(o)) % 2, 2)
        new[:, d] = moved
        out[:, j] = new @ w
    start = sum(2 * w[i] for i in vert)
    return out, start


def phase1(P, metric):
    moves = metric_moves(P, metric)
    costs = [1] * len(moves)
    ca = [piece_action(P, m, P.corners, 3) for _, m in moves]
    ea = [piece_action(P, m, P.edges, 2) for _, m in moves]
    co = orient_table([a[0] for a in ca], [a[1] for a in ca], 3)
    par = np.array([parity(a[0]) for a in ca])
    n = P.p.n
    vert = range(2 * n, 3 * n)
    ec, estart = edge_class_table(
        [a[0] for a in ea], [a[1] for a in ea], vert
    )
    nc, ne = co.shape[0], ec.shape[0]

    def step(s, j):
        c, rest = np.divmod(s, 2 * ne)
        p, e = np.divmod(rest, ne)
        return (co[c, j] * 2 + (p ^ par[j])) * ne + ec[e, j]

    return layered_bfs(nc * 2 * ne, estart, step, costs)


def phase2(P, metric):
    n = P.p.n
    names, gens = [], []
    for f, m in P.p.moves.items():
        if f in ("T", "B"):
            inv = [0] * len(m)
            for a, b in enumerate(m):
                inv[b] = a
            names += [f, f + "'"]
            gens += [m, inv]
        else:
            names.append("2" + f)
            gens.append([m[i] for i in m])
    costs = [
        2 if metric == "q" and g.startswith("2") else 1 for g in names
    ]
    ca = [piece_action(P, m, P.corners, 3)[0] for m in gens]
    ea = [piece_action(P, m, P.edges, 2) for m in gens]
    cp = perm_table(ca)
    tb = perm_table([a[0][: 2 * n] for a in ea])
    vt = vertical_table(ea, n)
    s1, s2, s3 = cp.shape[0], tb.shape[0], vt.shape[0]

    def step(s, j):
        a, rest = np.divmod(s, s2 * s3)
        b, c = np.divmod(rest, s3)
        return (cp[a, j] * s2 + tb[b, j]) * s3 + vt[c, j]

    return layered_bfs(s1 * s2 * s3, 0, step, costs)


def vertical_table(ea, n):
    from math import factorial

    from coords import rank_perm, unrank_perm

    k = n
    states = []
    for r in range(factorial(k)):
        for bits in range(2**k):
            states.append((r, bits))
    out = np.empty((len(states), len(ea)), dtype=np.int32)
    for j, (dest, delta) in enumerate(ea):
        d = [x - 2 * n for x in dest[2 * n :]]
        o = delta[2 * n :]
        for idx, (r, bits) in enumerate(states):
            perm = unrank_perm(r, k)
            new = [0] * k
            nb = 0
            for i in range(k):
                new[d[i]] = perm[i]
                b = ((bits >> i) & 1) ^ o[i]
                nb |= b << d[i]
            out[idx, j] = rank_perm(new) * 2**k + nb
    return out


def main():
    metric = sys.argv[1] if len(sys.argv) > 1 else "h"
    P = Pieces(3)
    d1 = phase1(P, metric)
    h1 = histogram(d1)
    d2 = phase2(P, metric)
    h2 = histogram(d2)
    print("metric", metric)
    print("phase1", len(h1) - 1, sum(h1), h1)
    print("phase2", len(h2) - 1, sum(h2), h2)
    print("upper bound", len(h1) + len(h2) - 2)


if __name__ == "__main__":
    main()

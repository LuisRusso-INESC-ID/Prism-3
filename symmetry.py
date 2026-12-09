"""Symmetries of Prism_3 acting on moves and on the cosets of H.

Writes tables/canon.bin: the cosets at phase-1 distance at least
MIN that are the smallest in their class under the 12 symmetries,
and tables/weight.bin: the size of each class.  For MIN other than
4 the files are canonMIN.bin and weightMIN.bin.
"""

import sys
from pathlib import Path

import numpy as np

from coords import metric_moves
from export_coset import coset_tables
from pieces import Pieces, compose, inverse
from prism import ends
from twophase import phase1

N = 3


def vertex_map(kind):
    def rot(v):
        return (v[0], (v[1] + 1) % N)

    def mirror(v):
        return (v[0], -v[1] % N)

    def flip(v):
        return ("b" if v[0] == "t" else "t", v[1])

    return {"rot": rot, "mirror": mirror, "flip": flip}[kind]


def face_of(p, cycle):
    s = set(cycle)
    for f, cyc in p.faces.items():
        if set(cyc) == s:
            return f
    raise ValueError(cycle)


def sticker_perm(p, kind):
    vm = vertex_map(kind)
    out = [0] * len(p.stickers)
    label = {ends(e, N): e for e in p.edge_faces}
    for k, s in enumerate(p.stickers):
        f = face_of(p, [vm(v) for v in p.faces[s[1]]])
        if s[0] == "c":
            t = ("c", f, vm(s[2]))
        else:
            img = frozenset(vm(v) for v in ends(s[2], N))
            t = ("e", f, label[img])
        out[k] = p.index[t]
    return out


def move_map(P, sigma, moves):
    """Index of sigma^-1 m sigma for every move m."""
    perms = [tuple(m) for _, m in moves]
    si = inverse(sigma)
    out = []
    for _, m in moves:
        c = tuple(compose(si, m, sigma))
        out.append(perms.index(c))
    return out


def group(P, moves):
    gens = [sticker_perm(P.p, k) for k in ("rot", "mirror", "flip")]
    ident = list(range(len(P.p.stickers)))
    elems = {tuple(ident)}
    front = [ident]
    while front:
        new = []
        for x in front:
            for g in gens:
                y = tuple(compose(x, g))
                if y not in elems:
                    elems.add(y)
                    new.append(list(y))
        front = new
    return [move_map(P, list(e), moves) for e in elems]


def coset_action(d1, cmove, mm, inv_move):
    """A(c) for the symmetry with move map mm, built by layers."""
    size = d1.shape[0]
    act = np.full(size, -1, dtype=np.int64)
    start = int(np.flatnonzero(d1 == 0)[0])
    act[start] = start
    for d in range(1, d1.max() + 1):
        layer = np.flatnonzero(d1 == d)
        parent = np.full(layer.shape, -1, dtype=np.int64)
        pmove = np.full(layer.shape, -1, dtype=np.int64)
        for m in range(len(mm)):
            nb = cmove(layer, m)
            ok = (parent < 0) & (d1[nb] == d - 1)
            parent[ok] = nb[ok]
            pmove[ok] = m
        for m in range(len(mm)):
            sel = pmove == m
            act[layer[sel]] = cmove(act[parent[sel]], mm[inv_move[m]])
    return act


def main(minimum, out=Path("tables")):
    P = Pieces(N)
    moves = metric_moves(P, "h")
    names = [n for n, _ in moves]
    inv_move = [names.index(inv_name(n)) for n in names]
    co, par, ec, _ = coset_tables(P)
    ne = ec.shape[0]

    def cmove(c, m):
        e = c % ne
        rest = c // ne
        p, k = rest % 2, rest // 2
        return (co[k, m] * 2 + (p ^ par[m])) * ne + ec[e, m]

    d1 = phase1(P, "h")
    valid = d1 >= 0
    maps = group(P, moves)
    print("symmetries", len(maps))
    acts = []
    for mm in maps:
        a = coset_action(d1, cmove, mm, inv_move)
        idx = np.flatnonzero(valid)
        assert (a[idx] >= 0).all()
        assert (d1[a[idx]] == d1[idx]).all()
        assert len(np.unique(a[idx])) == len(idx)
        for m in range(len(names)):
            lhs = a[cmove(idx, m)]
            rhs = cmove(a[idx], mm[m])
            assert (lhs == rhs).all()
        acts.append(a)
    idx = np.flatnonzero(valid & (d1 >= minimum))
    imgs = np.stack([a[idx] for a in acts])
    canon = idx[(imgs >= idx).all(axis=0)]
    weight = np.array(
        [
            len(np.unique(imgs[:, np.searchsorted(idx, c)]))
            for c in canon
        ]
    )
    tag = "" if minimum == 4 else str(minimum)
    canon.astype(np.int32).tofile(out / f"canon{tag}.bin")
    weight.astype(np.int32).tofile(out / f"weight{tag}.bin")
    print(
        "cosets",
        len(idx),
        "classes",
        len(canon),
        "check",
        weight.sum(),
    )


def inv_name(n):
    f, k = n.split("^")
    p = 3 if f in ("T", "B") else 4
    return f"{f}^{(p - int(k)) % p}"


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)

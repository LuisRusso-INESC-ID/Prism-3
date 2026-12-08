"""Write the coset and H tables of Prism_3 (FTM) for coset.c."""

from pathlib import Path

import numpy as np

from coords import (
    metric_moves,
    orient_table,
    perm_table,
    piece_action,
)
from pieces import Pieces
from twophase import edge_class_table, parity, phase1, vertical_table


def h_tables(P):
    gens = []
    for f, m in P.p.moves.items():
        if f in ("T", "B"):
            inv = [0] * len(m)
            for a, b in enumerate(m):
                inv[b] = a
            gens += [m, inv]
        else:
            gens.append([m[i] for i in m])
    ca = [piece_action(P, m, P.corners, 3)[0] for m in gens]
    ea = [piece_action(P, m, P.edges, 2) for m in gens]
    return (
        perm_table(ca),
        perm_table([a[0][:6] for a in ea]),
        vertical_table(ea, 3),
    )


def coset_tables(P):
    moves = metric_moves(P, "h")
    ca = [piece_action(P, m, P.corners, 3) for _, m in moves]
    ea = [piece_action(P, m, P.edges, 2) for _, m in moves]
    co = orient_table([a[0] for a in ca], [a[1] for a in ca], 3)
    par = np.array([parity(a[0]) for a in ca], dtype=np.int32)
    ec, start = edge_class_table(
        [a[0] for a in ea], [a[1] for a in ea], range(6, 9)
    )
    return co, par, ec, start


def main(out=Path("tables")):
    P = Pieces(3)
    hc, ht, hv = h_tables(P)
    co, par, ec, start = coset_tables(P)
    d1 = phase1(P, "h")
    for name, a in (
        ("hcp", hc),
        ("htb", ht),
        ("hvt", hv),
        ("pco", co),
        ("ppar", par),
        ("pec", ec),
    ):
        a.astype(np.int32).tofile(out / f"{name}.bin")
    d1.tofile(out / "pd1.bin")
    (out / "pstart.txt").write_text(f"{start}\n")
    print(hc.shape, ht.shape, hv.shape, co.shape, ec.shape, start)


if __name__ == "__main__":
    main()

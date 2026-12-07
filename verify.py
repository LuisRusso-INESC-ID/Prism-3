"""Check ida.c solutions on the sticker model: applying the
position's scramble and then the solution must give the identity.
The position is rebuilt from its coordinates as a permutation of
the pieces, and the solution is applied piece by piece."""

import sys
from pathlib import Path

from coords import piece_action, unrank_perm
from pieces import Pieces, word


def digits(r, k, mod):
    out = []
    for i in range(k - 1):
        out.append((r // mod ** (k - 2 - i)) % mod)
    out.append(-sum(out) % mod)
    return out


def apply(state, act, mod):
    perm, ori = state
    dest, delta = act
    p, o = [0] * len(perm), [0] * len(perm)
    for i in range(len(perm)):
        p[dest[i]] = perm[i]
        o[dest[i]] = (ori[i] + delta[i]) % mod
    return p, o


def solved(P, coords, moves):
    cp, co, ep, eo = coords
    c = (unrank_perm(cp, 6), digits(co, 6, 3))
    e = (unrank_perm(ep, 9), digits(eo, 9, 2))
    for mv in moves:
        f, k = mv.split("^")
        m = word(P.p, f"{k}{f}" if k != "1" else f)
        c = apply(c, piece_action(P, m, P.corners, 3), 3)
        e = apply(e, piece_action(P, m, P.edges, 2), 2)
    ok_c = c == (list(range(6)), [0] * 6)
    return ok_c and e == (list(range(9)), [0] * 9)


def lines(name):
    return Path(name).read_text().splitlines()


def main():
    P = Pieces(3)
    states = [list(map(int, x.split())) for x in lines(sys.argv[1])]
    sols = [x.split() for x in lines(sys.argv[2])]
    bad = sum(
        not solved(P, s, sol[2:]) or int(sol[0]) != len(sol) - 2
        for s, sol in zip(states, sols)
    )
    print(len(sols), "solutions,", bad, "wrong")


if __name__ == "__main__":
    main()

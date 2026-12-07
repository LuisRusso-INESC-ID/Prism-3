"""Positions of Prism_3 as coordinates "cp co ep eo" for ida.c.

`random N SEED` prints N uniformly random positions; `deep METRIC`
prints the positions whose corners and edges are both as far as
possible from solved.
"""

import random
import sys

import numpy as np

from coords import rank_perm, unrank_perm
from twophase import parity

CO, EO = 243, 256


def orient_index(digits, mod):
    r = 0
    for d in digits[:-1]:
        r = r * mod + d
    return r


def random_state(rng):
    c = list(range(6))
    e = list(range(9))
    rng.shuffle(c)
    rng.shuffle(e)
    if parity(c) != parity(e):
        e[0], e[1] = e[1], e[0]
    co = [rng.randrange(3) for _ in range(5)]
    co.append(-sum(co) % 3)
    eo = [rng.randrange(2) for _ in range(8)]
    eo.append(sum(eo) % 2)
    return (
        rank_perm(c),
        orient_index(co, 3),
        rank_perm(e),
        orient_index(eo, 2),
    )


def deep(metric):
    cd = np.fromfile(f"tables/cd_{metric}.bin", dtype=np.int8)
    ed = np.fromfile(f"tables/ed_{metric}.bin", dtype=np.int8)
    cs = np.flatnonzero(cd == cd.max())
    es = np.flatnonzero(ed == ed.max())
    for c in cs:
        cpar = parity(unrank_perm(int(c) // CO, 6))
        for e in es:
            if parity(unrank_perm(int(e) // EO, 9)) == cpar:
                print(c // CO, c % CO, e // EO, e % EO)


def main():
    if sys.argv[1] == "random":
        rng = random.Random(int(sys.argv[3]))
        for _ in range(int(sys.argv[2])):
            print(*random_state(rng))
    else:
        deep(sys.argv[2])


if __name__ == "__main__":
    main()

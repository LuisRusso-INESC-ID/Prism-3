"""Check coset bounds against optimal solutions: for each solved
position, print its coset code; with a bounds file, report the
positions whose optimal length exceeds the bound of their coset.

Usage: validate_coset.py POSITIONS SOLUTIONS [BOUNDS]
"""

import sys
from pathlib import Path

from coords import unrank_perm
from twophase import parity

NE = 3**9


def digits(r, k, mod):
    out = [(r // mod ** (k - 2 - i)) % mod for i in range(k - 1)]
    return out + [-sum(out) % mod]


def coset(cp, co, ep, eo):
    p = parity(unrank_perm(cp, 6))
    perm, ori = unrank_perm(ep, 9), digits(eo, 9, 2)
    e = 0
    for i in range(9):
        e = 3 * e + (2 if perm[i] >= 6 else ori[i])
    return (co * 2 + p) * NE + e


def main():
    pos = Path(sys.argv[1]).read_text().split("\n")
    sol = Path(sys.argv[2]).read_text().split("\n")
    pairs = [
        (coset(*map(int, a.split())), int(b.split()[0]))
        for a, b in zip(pos, sol)
        if a.strip() and b.strip()
    ]
    if len(sys.argv) < 4:
        for c, _ in pairs:
            print(c, 0, 0)
        return
    bound = {}
    for line in Path(sys.argv[3]).read_text().splitlines():
        c, _, b = map(int, line.split()[:3])
        bound[c] = b
    bad = [(c, n) for c, n in pairs if n > bound[c]]
    print(len(pairs), "positions,", len(bad), "above the bound")
    for c, n in bad:
        print(c, n, bound[c])


if __name__ == "__main__":
    main()

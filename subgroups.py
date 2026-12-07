"""Orders of some subgroups of Rubik(Prism_n)."""

import sys

from sympy.combinatorics import Permutation, PermutationGroup

from prism import Prism, bound


def order(p, faces):
    return PermutationGroup(
        [Permutation(p.moves[f]) for f in faces]
    ).order()


def main(top):
    for n in range(3, top + 1):
        p = Prism(n)
        belt = [f"S{i}" for i in range(n)]
        row = {
            "S0,S1": order(p, ["S0", "S1"]),
            "T,S0": order(p, ["T", "S0"]),
            "belt": order(p, belt),
        }
        row["full/belt"] = bound(n) // row["belt"]
        print(n, row, flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)

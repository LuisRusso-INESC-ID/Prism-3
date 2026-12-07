import sys

from sympy.combinatorics import Permutation, PermutationGroup

from prism import Prism, bound


def order(n):
    p = Prism(n)
    gens = [Permutation(m) for m in p.moves.values()]
    return PermutationGroup(gens).order()


def main(top):
    for n in range(3, top + 1):
        g = order(n)
        print(n, g, bound(n), g == bound(n), flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)

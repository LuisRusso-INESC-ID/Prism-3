import unittest

from sympy.combinatorics import Permutation, PermutationGroup

from bfs import bfs
from blocks import BLOCKS, describe, zeta_flip
from coords import tables
from counting import counting
from pieces import Pieces
from prism import Prism, bound
from twophase import parity
from web import puzzle


def group(n, faces):
    p = Prism(n)
    return PermutationGroup([Permutation(p.moves[f]) for f in faces])


class Blocks(unittest.TestCase):
    def test_uniform_in_n(self):
        ref = {k: describe(9, w) for k, w in BLOCKS.items()}
        for n in range(3, 31):
            for k, w in BLOCKS.items():
                if k == "belt3" and n == 3:
                    continue
                with self.subTest(n=n, block=k):
                    self.assertEqual(describe(n, w), ref[k])

    def test_zeta_flip(self):
        for n in range(3, 32, 2):
            c, e = describe(n, zeta_flip(n))
            self.assertEqual(c, [])
            self.assertEqual(e, [("v0", "v0", 1), ("v2", "v2", 1)])


class Invariants(unittest.TestCase):
    def test_moves(self):
        for n in range(2, 9):
            P = Pieces(n)
            for m in P.p.moves.values():
                cs, es = P.view(m)
                self.assertEqual(sum(o for _, o in cs) % 3, 0)
                self.assertEqual(sum(o for _, o in es) % 2, 0)
                cp = parity([d for d, _ in cs])
                self.assertEqual(cp, parity([d for d, _ in es]))


class Orders(unittest.TestCase):
    def test_full(self):
        for n in range(2, 7):
            faces = ["T", "B"] + [f"S{i}" for i in range(n)]
            self.assertEqual(group(n, faces).order(), bound(n))

    def test_cube(self):
        self.assertEqual(bound(4), 43252003274489856000)

    def test_belt(self):
        self.assertEqual(group(2, ["S0", "S1"]).order(), 48)
        for n in range(3, 7):
            g = group(n, [f"S{i}" for i in range(n)]).order()
            index = 1 if n % 2 else 2 ** (3 * n - 1)
            self.assertEqual(g * index, bound(n))

    def test_two_squares(self):
        for n in range(3, 7):
            self.assertEqual(group(n, ["S0", "S1"]).order(), 73483200)


class Distances(unittest.TestCase):
    def test_corners_prism3(self):
        for metric, god in (("h", 8), ("q", 9)):
            _, pt, ot = tables(3, "c", metric)
            counts = bfs(pt, ot)
            self.assertEqual(sum(counts), 174960)
            self.assertEqual(len(counts) - 1, god)

    def test_corners_cylinder(self):
        for metric in ("h", "q"):
            _, pt, ot = tables(2, "c", metric)
            counts = bfs(pt, ot)
            self.assertEqual(sum(counts), 648)
            self.assertEqual(len(counts) - 1, 8)

    def test_counting_cube(self):
        self.assertEqual(counting(4, "h")[0], 18)
        self.assertEqual(counting(4, "q")[0], 21)


if __name__ == "__main__":
    unittest.main()


class Web(unittest.TestCase):
    def test_arrows(self):
        for n in range(2, 9):
            p = puzzle(n)
            starts = [a[2] for a in p["arrows"]]
            self.assertEqual(
                len(starts), 2 * len(p["faces"]) - 2 * (n == 2)
            )
            self.assertEqual(len(set(starts)), len(starts))

    def test_numbers(self):
        for n in range(2, 9):
            p = puzzle(n)
            refs = {r[1] for r in p["refs"]}
            self.assertEqual(len(refs), 5 * n)
            for t, k in enumerate(p["num"]):
                self.assertEqual(k == 0, t in refs)

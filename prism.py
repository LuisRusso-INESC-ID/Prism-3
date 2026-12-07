"""Sticker model of the n-gonal prism puzzle Rubik(Prism_n)."""


def faces(n):
    out = {"T": [("t", i) for i in range(n)]}
    out["B"] = [("b", -i % n) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        out[f"S{i}"] = [("t", j), ("t", i), ("b", i), ("b", j)]
    return out


def edges_of(cycle):
    p = len(cycle)
    return [
        frozenset((cycle[k], cycle[(k + 1) % p])) for k in range(p)
    ]


class Prism:
    def __init__(self, n, centres=False):
        self.n = n
        self.faces = faces(n)
        self.edge_faces = {}
        for f, cyc in self.faces.items():
            for e in edges_of(cyc):
                self.edge_faces.setdefault(e, []).append(f)
        self.stickers = self.make_stickers(centres)
        self.index = {s: k for k, s in enumerate(self.stickers)}
        self.moves = {f: self.turn(f) for f in self.faces}

    def make_stickers(self, centres):
        out = []
        for f, cyc in self.faces.items():
            out += [("c", f, v) for v in cyc]
            out += [("e", f, e) for e in edges_of(cyc)]
            if centres:
                out.append(("z", f))
        return out

    def other(self, f, e):
        a, b = self.edge_faces[e]
        return b if a == f else a

    def turn(self, f):
        cyc = self.faces[f]
        es = edges_of(cyc)
        p = len(cyc)
        nb = [self.other(f, e) for e in es]
        img = {}
        for k in range(p):
            k1 = (k + 1) % p
            v, w = cyc[k], cyc[k1]
            img[("c", f, v)] = ("c", f, w)
            img[("c", nb[k - 1], v)] = ("c", nb[k], w)
            img[("c", nb[k], v)] = ("c", nb[k1], w)
            img[("e", f, es[k])] = ("e", f, es[k1])
            img[("e", nb[k], es[k])] = ("e", nb[k1], es[k1])
        return self.perm(img)

    def perm(self, img):
        out = list(range(len(self.stickers)))
        for s, t in img.items():
            out[self.index[s]] = self.index[t]
        return out


def bound(n):
    from math import factorial

    return (
        2 ** (3 * n - 1)
        * 3 ** (2 * n - 1)
        * factorial(2 * n)
        * factorial(3 * n)
        // 2
    )

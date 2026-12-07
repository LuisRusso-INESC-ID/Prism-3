"""Piece-level view of sticker permutations of Prism_n."""

from prism import Prism


class Pieces:
    def __init__(self, n):
        self.p = Prism(n)
        self.corners = self.corner_stickers()
        self.edges = self.edge_stickers()
        self.where = {}
        for kind, table in (("c", self.corners), ("e", self.edges)):
            for k, sts in enumerate(table):
                for o, s in enumerate(sts):
                    self.where[s] = (kind, k, o)

    def corner_stickers(self):
        p = self.p
        out = []
        for v in [("t", i) for i in range(p.n)] + [
            ("b", i) for i in range(p.n)
        ]:
            ref = "T" if v[0] == "t" else "B"
            fs = [f for f, cyc in p.faces.items() if v in cyc]
            fs = self.ccw(v, ref, fs)
            out.append([p.index[("c", f, v)] for f in fs])
        return out

    def ccw(self, v, ref, fs):
        p = self.p
        order = [ref]
        while len(order) < 3:
            cyc = p.faces[order[-1]]
            k = cyc.index(v)
            e = frozenset((v, cyc[k - 1]))
            order.append(p.other(order[-1], e))
        return order

    def edge_stickers(self):
        p = self.p
        n = p.n
        out = []
        for i in range(n):
            j = (i + 1) % n
            top = frozenset((("t", i), ("t", j)))
            out.append([("T", top), (f"S{i}", top)])
        for i in range(n):
            j = (i + 1) % n
            bot = frozenset((("b", i), ("b", j)))
            out.append([("B", bot), (f"S{i}", bot)])
        for i in range(n):
            ver = frozenset((("t", i), ("b", i)))
            out.append([(f"S{i}", ver), (f"S{(i - 1) % n}", ver)])
        return [[p.index[("e", f, e)] for f, e in x] for x in out]

    def view(self, m):
        cs = [self.where[m[s[0]]][1:] for s in self.corners]
        es = [self.where[m[s[0]]][1:] for s in self.edges]
        return cs, es

    def support(self, m):
        cs, es = self.view(m)
        c = {k for k, x in enumerate(cs) if x != (k, 0)}
        e = {k for k, x in enumerate(es) if x != (k, 0)}
        return c, e

    def corner_name(self, k):
        n = self.p.n
        return f"t{k}" if k < n else f"b{k - n}"

    def edge_name(self, k):
        n = self.p.n
        return ("u", "d", "v")[k // n] + str(k % n)


def compose(*ms):
    out = list(range(len(ms[0])))
    for m in ms:
        out = [m[x] for x in out]
    return out


def inverse(m):
    out = [0] * len(m)
    for s, t in enumerate(m):
        out[t] = s
    return out


def word(p, w):
    """Apply a word like "S0 T' S1 2B" left to right."""
    ms = []
    for tok in w.split():
        k = 1
        if tok[0].isdigit():
            k, tok = int(tok[0]), tok[1:]
        m = p.moves[tok.rstrip("'")]
        if tok.endswith("'"):
            m = inverse(m)
        ms += [m] * k
    return compose(*ms) if ms else list(range(len(p.stickers)))

"""The elements used in the proofs that Rubik(Prism_n) is full."""

from pieces import Pieces, word


def inv(w):
    out = []
    for t in reversed(w.split()):
        if t.startswith("2"):
            out.append(t)
        elif t.endswith("'"):
            out.append(t[:-1])
        else:
            out.append(t + "'")
    return " ".join(out)


def shift(w, i, n):
    """The word w with every S_k replaced by S_{k+i}."""
    out = []
    for t in w.split():
        pre = "2" if t.startswith("2") else ""
        core = t.lstrip("2")
        suf = "'" if core.endswith("'") else ""
        core = core.rstrip("'")
        if core[0] == "S":
            core = f"S{(int(core[1:]) + i) % n}"
        out.append(pre + core + suf)
    return " ".join(out)


def comm(x, y):
    return " ".join([x, y, inv(x), inv(y)])


EDGE3 = "S0 S1 S0 S1 S0 S1' S0' S1' S0' S1'"
EDGE3B = "S0' S1' S0' S1' S0' S1 S0 S1 S0 S1"
TWIST = " ".join(["S0 S1 S0' 2S1 S0 2S1"] * 4)
CORNER3 = comm("S0 T S0'", "B")
BELT3 = comm("S1 S0 S1'", "S2'")
FLIP = " ".join(
    ["S0' B'", EDGE3, "B S0", "S1 S0'", inv(EDGE3), "S0 S1'"]
)
ZETA = "S0 S1 2S0 S1' S0' S1' S0' 2S1 S0 S1"

BLOCKS = {
    "corner3": CORNER3,
    "belt3": BELT3,
    "twist": TWIST,
    "edge3": EDGE3,
    "edge3b": EDGE3B,
    "flip": FLIP,
    "zeta": ZETA,
}


def zeta_flip(n):
    """For odd n, a product of shifts of ZETA flipping v0, v2."""
    seq = [0, 0] + list(range(1, n - 1, 2))
    for i in range(n - 3, 1, -2):
        seq += [i, i]
    return " ".join(shift(ZETA, i, n) for i in seq)


def describe(n, w):
    P = Pieces(n)
    m = word(P.p, w)
    cs, es = P.view(m)
    c, e = P.support(m)
    cn = [
        (P.corner_name(k), P.corner_name(cs[k][0]), cs[k][1])
        for k in sorted(c)
    ]
    en = [
        (P.edge_name(k), P.edge_name(es[k][0]), es[k][1])
        for k in sorted(e)
    ]
    return cn, en


if __name__ == "__main__":
    for name, w in BLOCKS.items():
        print(name, len(w.split()), describe(6, w))

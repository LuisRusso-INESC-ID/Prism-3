"""Exact distances of the 2-gonal prism, the impossible cylinder:
corners alone, edges alone and the whole puzzle, by breadth-first
search over all positions."""

import numpy as np

from bfs import distances
from coords import tables


def combined(n, kind, metric):
    _, ptab, otab = tables(n, kind, metric)
    osize = otab.shape[0]
    p = np.repeat(np.arange(ptab.shape[0]), osize)
    o = np.tile(np.arange(osize), ptab.shape[0])
    return ptab[p].astype(np.int64) * osize + otab[o]


def path(a, b, dist, names, x):
    osize = b.shape[0]
    word = []
    while dist[x] > 0:
        p, o = divmod(x, osize)
        for j in range(a.shape[1]):
            y = int(a[p, j]) * osize + int(b[o, j])
            if dist[y] == dist[x] - 1:
                word.append(names[j])
                x = y
                break
    return word


def inverse(word):
    out = []
    for m in reversed(word):
        f, k = m.split("^")
        p = 2 if f in ("T", "B") else 4
        out.append(f"{f}^{(p - int(k)) % p}")
    return out


def main():
    out = []
    for metric in ("h", "q"):
        c = combined(2, "c", metric)
        e = combined(2, "e", metric)
        for name, a, b in (
            ("corners", c[:1] * 0, c),
            ("edges", e[:1] * 0, e),
            ("whole", c, e),
        ):
            counts, _ = distances(a, b)
            out.append(f"{metric} {name}: {sum(counts)} positions")
            out += [
                f"{metric} {name} {d} {k}"
                for d, k in enumerate(counts)
            ]
            print(out[-1], flush=True)
        names = tables(2, "c", metric)[0]
        _, dist = distances(c, e)
        far = np.flatnonzero(dist == dist.max())
        word = inverse(path(c, e, dist, names, int(far[0])))
        out.append(f"{metric} antipode:")
        out += [
            " ".join(word[i : i + 8]) for i in range(0, len(word), 8)
        ]
    with open("results/cylinder.txt", "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

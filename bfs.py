"""Exact distance distributions by breadth-first search."""

import sys

import numpy as np

from coords import tables


def bfs(ptab, otab):
    return distances(ptab, otab)[0]


def distances(ptab, otab):
    osize = otab.shape[0]
    size = ptab.shape[0] * osize
    dist = np.full(size, -1, dtype=np.int8)
    dist[0] = 0
    counts = [1]
    d = 0
    while True:
        front = np.flatnonzero(dist == d)
        p, o = np.divmod(front, osize)
        for j in range(ptab.shape[1]):
            nb = ptab[p, j].astype(np.int64) * osize + otab[o, j]
            nb = nb[dist[nb] < 0]
            dist[nb] = d + 1
        new = int(np.count_nonzero(dist == d + 1))
        if new == 0:
            return counts, dist
        counts.append(new)
        d += 1


def main():
    n, kind, metric = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    _, ptab, otab = tables(n, kind, metric)
    counts = bfs(ptab, otab)
    print(n, kind, metric, len(counts) - 1, sum(counts), counts)


if __name__ == "__main__":
    main()
